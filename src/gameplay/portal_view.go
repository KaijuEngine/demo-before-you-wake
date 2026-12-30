package gameplay

import (
	"errors"
	"fmt"
	"log/slog"
	"runtime"

	"kaijuengine.com/engine"
	"kaijuengine.com/engine/cameras"
	"kaijuengine.com/engine/geometry"
	"kaijuengine.com/matrix"
	"kaijuengine.com/rendering"
	"kaijuengine.com/rendering/lighting"
)

// Only the primary eye sees this layer. Rays through any live window
// therefore cannot reach another render target, even through a second joint.
const portalLayer rendering.RenderLayerMask = 1 << 17

type portalScreen struct {
	lens              portalLens
	aperture          matrix.Transform
	lastWindow        portalWindow
	lastEye           matrix.Vec3
	view              *rendering.RenderView
	target            *rendering.RenderTarget
	bind              func(*rendering.Texture)
	fallback, surface rendering.DrawInstance
	texture           *rendering.Texture
	onHide            int64
	live              bool
	lastExit          engine.EntityId
	phase             matrix.Float
}

// The aperture is the literal near plane of an asymmetric perspective camera.
// This gives parallax for arbitrary eye positions without screen-space UVs,
// clipping distant geometry against the wrong plane, or sampling past the border.
type portalLens struct {
	*cameras.StandardCamera
	projection, inverse matrix.Mat4
	frustum             geometry.Frustum
}

func (l *portalLens) Projection() matrix.Mat4                   { return l.projection }
func (l *portalLens) InverseProjection() matrix.Mat4            { return l.inverse }
func (l *portalLens) Frustum() geometry.Frustum                 { return l.frustum }
func (l *portalLens) LightFrustumCSMProjections() []matrix.Mat4 { return []matrix.Mat4{l.projection} }

func (l *portalLens) lookThrough(out portalFrame, eye matrix.Vec3, width, height, far matrix.Float) {
	d := max(eye[2], .005)
	eye[2] = d
	center := out.center.Add(out.emerge(eye))
	near := d + .004
	far = max(near+1, far)
	l.SetProperties(60, float32(near), float32(far), l.Width(), l.Height())
	l.SetPositionAndLookAtWithUp(center, center.Add(out.front), out.up)
	// Kaiju uses top-left image coordinates. Clip depth on Vulkan and
	// WebGPU is zero to one. Stop precisely at the far face of the joint.
	l.projection = matrix.Mat4{
		2 * d / width, 0, 0, 0,
		0, -2 * d / height, 0, 0,
		-2 * eye[0] / width, 2 * eye[1] / height, far / (near - far), -1,
		0, 0, near * far / (near - far), 0,
	}
	l.inverse = l.projection
	l.inverse.Inverse()
	l.frustum.ExtractPlanes(matrix.Mat4Multiply(l.View(), l.projection))
}

func (p *Portal) inView(f portalFrame, eye cameras.Camera) bool {
	delta := eye.Position().Subtract(f.center)
	if delta.Dot(f.front) <= 0 || delta.LengthSquared() > p.Range*p.Range || p.Width <= 0 || p.Height <= 0 {
		return false
	}
	// Support of the oriented rectangle on each plane normal.
	for _, plane := range eye.Frustum().Planes {
		n := plane.Normal
		r := matrix.Abs(n.Dot(f.right))*p.Width*.5 + matrix.Abs(n.Dot(f.up))*p.Height*.5
		if n.Dot(f.center)+plane.Dot < -r {
			return false
		}
	}
	return true
}

func (p *Portal) dimensions() (int, int) {
	pixels := matrix.Float(max(64, min(1024, p.Pixels)))
	scale := pixels / max(p.Width, p.Height)
	return max(32, int(p.Width*scale+.5)), max(32, int(p.Height*scale+.5))
}

// Stage draws are world-layer objects. Reuse the exact prepared mesh,
// Material Studio program and instance parameters on an isolated layer.
// The authored sampler remains intact and immediately returns on disconnect.
func (p *Portal) open(ctx engine.Context) error {
	h, e := ctx.Host, ctx.Entity
	primary, _ := h.RenderViews.Default()
	prepared := h.Drawings.InspectTransform(&e.Transform, primary)
	if len(prepared) == 0 {
		// Stage may be in the pending draw queue until the first frame.
		return nil
	}
	sd := e.ShaderData()
	mesh, ok := h.MeshCache().FindMesh(prepared[0].Mesh)
	if !ok || sd == nil {
		return errors.New("missing aperture mesh or shader instance")
	}
	root, ok := h.MaterialCache().FindMaterial(prepared[0].Material)
	if !ok {
		return errors.New("missing aperture material")
	}
	mat := root.DynamicInstance(root.Textures)
	bind, err := h.Drawings.BindTextureSlot(mat, p.Slot)
	if err != nil {
		return err
	}
	w, ht := p.dimensions()
	if runtime.GOOS == "js" && primary.Options().Lighting.MemoryMiB == 32 && p.Walkable && max(w, ht) > 384 {
		top := max(w, ht)
		w, ht = w*384/top, ht*384/top
	}
	name := "joint-view-" + string(e.Id())
	target, err := h.RenderTargets.Create(rendering.RenderTargetOptions{Name: name, Width: w, Height: ht})
	if err != nil {
		return err
	}
	s := &portalScreen{target: target, bind: bind, fallback: sd}
	s.lens.StandardCamera = cameras.NewDefaultCamera(float32(w), float32(ht))
	s.lens.SetNumCSMCascades(1)
	opts := primary.Options()
	profile := opts.Lighting
	// One cascade, no secondary GI histories or post-processing feedback.
	if profile.MemoryMiB != 0 {
		profile.MemoryMiB = 32
		profile.Distance = min(profile.Distance, 32)
		if runtime.GOOS == "js" {
			profile.Distance = min(profile.Distance, 20)
			if !p.Walkable || opts.Lighting.MemoryMiB == 32 {
				profile.Enabled = false
			}
		}
		if runtime.GOOS == "js" {
			profile.Near = min(profile.Near, 8)
		} else {
			profile.Near = min(profile.Near, 10)
		}
		profile.Contact = 0
		profile.Detail = .125
		profile.Skylight = lighting.Skylight{}
		profile.RayTracing = lighting.RayTracing{}
		// A portal can first open while the player is using real-time GI.
		// Supplying a nil field keeps it on live lighting until the next switch.
		profile.BakedGI.Enabled = true
		// Beyond converts the sampled sRGB image back to linear before
		// the main camera's exposure and ACES. Do not tone-map it twice.
		profile.Post = lighting.PostPreset("2d")
		profile.Post.BypassPasses = true
	}
	s.view, err = h.RenderViews.Create(rendering.RenderViewOptions{
		Name: name, Target: target, Camera: &s.lens, Sort: -100, Clear: true,
		LayerMask: rendering.RenderLayerWorld, Lighting: profile, Sky: opts.Sky,
		WorldBackground: opts.WorldBackground,
	})
	if err != nil {
		h.RenderTargets.Destroy(name)
		return err
	}
	primary.SetLayerMask(primary.LayerMask() | portalLayer)
	s.surface = rendering.ReflectDuplicateDrawInstance(sd)
	s.surface.Deactivate()
	e.StoreShaderData(s.surface)
	// Keep the fallback and authored transform untouched. Only the
	// live draw contracts to the portion visible from the primary eye.
	s.aperture.Initialize(h.WorkGroup())
	s.aperture.SetParent(&e.Transform)
	s.aperture.SetLocalPosition(matrix.Vec3Zero())
	s.aperture.SetRotation(matrix.Vec3Zero())
	s.aperture.SetScale(matrix.Vec3One())
	h.Drawings.AddDrawing(rendering.Drawing{Mesh: mesh, Material: mat, ShaderData: s.surface,
		Layer: portalLayer, Transform: &s.aperture, ViewCuller: &h.Cameras.Primary, SkipShadows: true})
	s.onHide = e.OnDeactivate.Add(s.hide)
	p.screen = s
	return nil
}

func (s *portalScreen) hide() {
	if s == nil {
		return
	}
	s.view.SetEnabled(false)
	if s.live {
		s.surface.Deactivate()
		s.fallback.Activate()
		s.live = false
	}
}

// Use the projected footprint of the four corners. Coarse cadence is
// reserved for small windows, including those rotating almost edge-on.
func (p *Portal) distant(f portalFrame, eye cameras.Camera) bool {
	vp := matrix.Mat4Multiply(eye.View(), eye.Projection())
	dx, dy := f.right.Scale(.5*p.Width), f.up.Scale(.5*p.Height)
	var q [4]matrix.Vec2
	for i, v := range [4]matrix.Vec3{
		f.center.Subtract(dx).Subtract(dy), f.center.Add(dx).Subtract(dy),
		f.center.Add(dx).Add(dy), f.center.Subtract(dx).Add(dy),
	} {
		clip := matrix.Mat4MultiplyVec4(vp, v.AsVec4())
		if clip[3] <= .01 {
			return false
		}
		q[i] = matrix.Vec2{clip[0] / clip[3], clip[1] / clip[3]}
	}
	// Half the cross product of diagonals is area in a 2x2 NDC square.
	a, b := q[2].Subtract(q[0]), q[3].Subtract(q[1])
	return matrix.Abs(a[0]*b[1]-a[1]*b[0]) < 8*.10
}

func (s *portalScreen) due(dt, hz matrix.Float) bool {
	s.phase += min(1, max(0, dt*hz))
	if s.phase < 1 {
		return false
	}
	s.phase--
	return true
}

func (p *Portal) redraw(s *portalScreen, in portalFrame, camera cameras.Camera, eye matrix.Vec3, dt matrix.Float) bool {
	if !s.live || p.Exit != s.lastExit || p.DistantHz <= 0 {
		return true
	}
	// Reusing a distant door's texture while walking pins the destination
	// to the jambs until the next refresh. Compare with the last projection
	// in aperture space so strafing and approaching both keep parallax.
	if p.Walkable && eye != s.lastEye {
		return true
	}
	if s.lastWindow.width != p.Width || s.lastWindow.height != p.Height || !p.distant(in, camera) {
		return true
	}
	return s.due(dt, p.DistantHz)
}

func (p *Portal) LateUpdate(ctx engine.Context, dt matrix.Float) {
	h, e := ctx.Host, ctx.Entity
	if p.failed || !h.HasRenderer() {
		return
	}
	exit := h.EntityById(p.Exit)
	if exit == nil || exit == e || !exit.IsActive() {
		p.screen.hide()
		return
	}
	camera := h.PrimaryCamera()
	in := portalBasis(e)
	if !p.inView(in, camera) {
		p.screen.hide()
		return
	}
	if p.screen == nil {
		if err := p.open(ctx); err != nil {
			slog.Error("Opening joint view", "entity", e.Name(), "error", err)
			p.failed = true
		}
		if p.screen == nil {
			return
		}
	}
	s := p.screen
	eye := in.coordinates(camera.Position())
	if !p.redraw(s, in, camera, eye, dt) {
		// Retain the published image. Never show the dormant sampler here.
		s.view.SetEnabled(false)
		return
	}
	s.lastExit = p.Exit
	window := p.window(in, camera)
	out := portalBasis(exit)
	s.fitWindow(p, window)
	s.project(out, eye, window, matrix.Float(camera.FarPlane()))
	// Secondary views share the resident field. Ray tracing remains primary-only.
	if primary, ok := h.RenderViews.Default(); ok {
		opts := primary.Options()
		s.view.SetProbeField(opts.ActiveProbeField())
	}
	s.view.SetEnabled(true)
	tex, err := s.target.Texture(rendering.RenderTargetOutputColor)
	if errors.Is(err, rendering.ErrRenderTargetNotRealized) {
		return
	}
	if err != nil || tex == nil {
		slog.Error("Reading joint texture", "entity", e.Name(), "error", fmt.Sprint(err))
		s.hide()
		p.failed = true
		return
	}
	if s.texture != tex {
		s.bind(tex)
		s.texture = tex
	}
	if !s.live {
		s.fallback.Deactivate()
		s.surface.Activate()
		s.live = true
	}
}

func (p *Portal) Destroy(ctx engine.Context) {
	s := p.screen
	if s == nil {
		return
	}
	ctx.Entity.OnDeactivate.Remove(s.onHide)
	s.hide()
	s.bind(nil)
	s.surface.Destroy()
	s.aperture.SetParent(nil)
	ctx.Host.RenderViews.Destroy(s.view.Name())
	ctx.Host.RenderTargets.Destroy(s.target.Name())
	p.screen = nil
}

// Clip the walkable aperture to the player's frustum before projecting it.
// A player one step away sees only part of the plane. Feeding that
// crop to the secondary camera avoids magnifying a few pixels into the whole
// screen and prevents the exit frustum from opening towards 180 degrees.
type portalWindow struct {
	center        matrix.Vec3
	width, height matrix.Float
}

func (p *Portal) window(f portalFrame, camera cameras.Camera) portalWindow {
	window := portalWindow{width: p.Width, height: p.Height}
	if !p.Walkable {
		return window
	}
	x, y := p.Width*.5, p.Height*.5
	// An axis-aligned bounding box after each clip is not sufficient at
	// oblique angles. The convex polygon can grow by one vertex per plane.
	var a, b [12]matrix.Vec2
	a[0], a[1], a[2], a[3] = matrix.Vec2{-x, -y}, matrix.Vec2{x, -y}, matrix.Vec2{x, y}, matrix.Vec2{-x, y}
	count := 4
	for _, plane := range camera.Frustum().Planes {
		n := plane.Normal
		nx, ny := n.Dot(f.right), n.Dot(f.up)
		d := n.Dot(f.center) + plane.Dot
		last := a[count-1]
		prev := last[0]*nx + last[1]*ny + d
		m := 0
		for _, v := range a[:count] {
			current := v[0]*nx + v[1]*ny + d
			if (current < 0) != (prev < 0) {
				b[m] = last.Add(v.Subtract(last).Scale(prev / (prev - current)))
				m++
			}
			if current >= 0 {
				b[m] = v
				m++
			}
			last, prev = v, current
		}
		if m < 3 {
			return window
		}
		count = m
		a, b = b, a
	}
	left, bottom, right, top := x, y, -x, -y
	for _, v := range a[:count] {
		left, bottom = min(left, v[0]), min(bottom, v[1])
		right, top = max(right, v[0]), max(top, v[1])
	}
	// Expand slightly for sub-pixel jitter and the texture filter footprint.
	pad := matrix.Float(.014)
	left, bottom = max(-x, left-pad), max(-y, bottom-pad)
	right, top = min(x, right+pad), min(y, top+pad)
	window.center = matrix.Vec3{.5 * (right + left), .5 * (top + bottom), 0}
	window.width, window.height = right-left, top-bottom
	return window
}

func (s *portalScreen) project(out portalFrame, eye matrix.Vec3, w portalWindow, far matrix.Float) {
	s.lastEye = eye
	out.center = out.center.Add(out.emerge(w.center))
	s.lens.lookThrough(out, eye.Subtract(w.center), w.width, w.height, far)
}

// The cropped rectangle is expressed in the authored mesh's normalized
// coordinates. SetPosition uses a world offset even on parented transforms.
// Use local space to inherit the aperture's orientation and scale.
func (s *portalScreen) fitWindow(p *Portal, w portalWindow) {
	if s.lastWindow == w {
		return
	}
	s.aperture.SetLocalPosition(matrix.Vec3{w.center[0] / p.Width, w.center[1] / p.Height, 0})
	s.aperture.SetScale(matrix.Vec3{w.width / p.Width, w.height / p.Height, 1})
	s.lastWindow = w
}
