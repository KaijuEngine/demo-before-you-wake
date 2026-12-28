package gameplay

import (
	"kaijuengine.com/engine"
	"kaijuengine.com/engine/cameras"
	"kaijuengine.com/matrix"
	"testing"
)

func portalTestPair() (*engine.Host, *engine.Entity, *engine.Entity) {
	host := engine.NewHost("joint tests", nil, nil)
	a, b := host.NewEntity(), host.NewEntity()
	host.SetEntityId(a, "arch")
	host.SetEntityId(b, "receiver")
	for _, pair := range [][2]*engine.Entity{{a, b}, {b, a}} {
		engine.AddComponent(pair[0], Portal{
			Exit: pair[1].Id(), Width: 2.4, Height: 3, Clearance: .16, Walkable: true,
			Pixels: 384, Range: 28,
		})
	}
	a.Transform.SetScale(matrix.Vec3{2.4, 3, 1})
	b.Transform.SetPosition(matrix.Vec3{18, 5, -12})
	b.Transform.SetRotation(matrix.Vec3{0, 90, 0})
	return host, a, b
}

func portalNear(t *testing.T, got, want matrix.Vec3) {
	t.Helper()
	if got.Subtract(want).Length() > .0003 {
		t.Fatalf("got %v, want %v", got, want)
	}
}

func TestPortalWalkSweep(t *testing.T) {
	h, a, b := portalTestPair()
	v := matrix.Vec3{0, 0, -4}
	f := matrix.Vec3{0, -.1, -1}.Normal()
	prev, pos := matrix.Vec3{.4, .2, .3}, matrix.Vec3{.4, .2, -.25}
	p, g, w, ok := PortalCross(h, a, prev, pos, f, v, true)
	if !ok {
		t.Fatal("missing front to back crossing")
	}
	portalNear(t, p, matrix.Vec3{18.25, 5.2, -11.6})
	portalNear(t, w, matrix.Vec3{4, 0, 0})
	portalNear(t, g, matrix.Vec3{1, -.1, 0}.Normal())
	if _, _, _, ok := PortalCross(h, b, p, p.Add(w.Scale(.1)), g, w, true); ok {
		t.Fatal("re-entered moving away from receiver")
	}
	p, g, w, ok = PortalCross(h, b, p, p.Subtract(w.Scale(.125)), g.Negative(), w.Negative(), true)
	if !ok {
		t.Fatal("return crossing failed")
	}
	portalNear(t, p, matrix.Vec3{.4, .2, .25})
	portalNear(t, g, f.Negative())
	portalNear(t, w, v.Negative())
	if _, _, _, ok := PortalCross(h, a, prev.Add(matrix.Vec3Right()), pos.Add(matrix.Vec3Right()), f, v, true); ok {
		t.Fatal("passed through jamb")
	}
	engine.MustGetComponent[Portal](b).Walkable = false
	if _, _, _, ok := PortalCross(h, a, prev, pos, f, v, true); ok {
		t.Fatal("person entered a small spout")
	}
	b.Deactivate()
	if _, _, _, ok := PortalCross(h, a, prev, pos, f, v, false); ok {
		t.Fatal("inactive exit accepted a body")
	}
}

func TestPortalCisternMomentum(t *testing.T) {
	h, a, b := portalTestPair()
	a.Transform.SetRotation(matrix.Vec3{-90, 0, 0})
	b.Transform.SetRotation(matrix.Vec3{-30, 0, 0})
	v := matrix.Vec3{0, -20, 0}
	p, _, w, ok := PortalCross(h, a, matrix.Vec3{0, .4, 0}, matrix.Vec3{0, -.3, 0}, v.Normal(), v, false)
	if !ok {
		t.Fatal("fast weight skipped horizontal intake")
	}
	port := matrix.Vec3{0, .5, matrix.Sqrt(matrix.Float(.75))}
	portalNear(t, w, port.Scale(20))
	portalNear(t, p, b.Transform.WorldPosition().Add(port.Scale(.3)))
	if _, _, _, ok := PortalCross(h, a, matrix.Vec3{0, .4, 0}, matrix.Vec3{0, -.3, 0}, v.Normal(), v, true); ok {
		t.Fatal("walk transition should never roll a player")
	}
}

func TestPortalApertureParallax(t *testing.T) {
	_, _, b := portalTestPair()
	out := portalBasis(b)
	lens := portalLens{StandardCamera: cameras.NewDefaultCamera(320, 400)}
	lens.SetNumCSMCascades(1)
	for _, eye := range []matrix.Vec3{{0, 0, 5}, {.5, -.15, 2}, {-3, 1.5, .85}, {.25, .2, .15}} {
		lens.lookThrough(out, eye, 2.4, 3, 200)
		snap := cameras.NewSnapshotCamera(&lens)
		vp := matrix.Mat4Multiply(snap.View(), snap.Projection())
		for _, uv := range []matrix.Vec2{{0, 0}, {0, 1}, {1, 0}, {1, 1}, {.5, .5}} {
			origin := out.center.Add(out.emerge(eye))
			rim := out.center.Add(out.emerge(matrix.Vec3{(uv[0] - .5) * 2.4, (.5 - uv[1]) * 3, 0}))
			through := origin.Add(rim.Subtract(origin).Scale(3))
			clip := matrix.Mat4MultiplyVec4(vp, through.AsVec4())
			if clip[2] < 0 || clip[2] > clip[3] {
				t.Fatal("visible ray clipped", clip)
			}
			portalNear(t, matrix.Vec3{clip[0] / clip[3], clip[1] / clip[3], 0}, matrix.Vec3{2*uv[0] - 1, 2*uv[1] - 1, 0})
			if behind := matrix.Mat4MultiplyVec4(vp, rim.AsVec4()); behind[2] >= 0 {
				t.Fatal("destination backplate occludes the view")
			}
		}
	}
}

func TestPortalViewBudget(t *testing.T) {
	h, a, _ := portalTestPair()
	f := portalBasis(a)
	p := engine.MustGetComponent[Portal](a)
	p.Pixels = 9999
	if x, y := p.dimensions(); x != 819 || y != 1024 {
		t.Fatalf("unexpected cap %d x %d", x, y)
	}
	cam := h.PrimaryCamera()
	cam.SetPositionAndLookAt(matrix.Vec3{.1, 0, 5}, matrix.Vec3Zero())
	if !p.inView(f, cam) {
		t.Fatal("missed front face")
	}
	cam.SetLookAt(matrix.Vec3{30, 0, 5})
	if p.inView(f, cam) {
		t.Fatal("offscreen aperture still rendering")
	}
	for _, z := range []matrix.Float{-2, 30} {
		cam.SetPositionAndLookAt(matrix.Vec3{0, 0, z}, matrix.Vec3Zero())
		if p.inView(f, cam) {
			t.Fatalf("didn't cull view at %f", z)
		}
	}
}

func TestPortalCadence(t *testing.T) {
	h, a, _ := portalTestPair()
	p := engine.MustGetComponent[Portal](a)
	cam := h.PrimaryCamera()
	f := portalBasis(a)
	for _, z := range []matrix.Float{12, 3, .2} {
		cam.SetPositionAndLookAt(matrix.Vec3{0, 0, z}, matrix.Vec3Zero())
		if p.distant(f, cam) != (z == 12) {
			t.Fatalf("wrong coverage at z=%v", z)
		}
	}
	var s portalScreen
	var n int
	for i := 0; i < 120; i++ {
		if s.due(1.0/60, 24) {
			n++
		}
	}
	if n != 48 {
		t.Fatalf("expected 48 redraws in two seconds, got %d", n)
	}
	cam.SetNearPlane(.045)
	if _, _, _, ok := PortalCross(h, a, matrix.Vec3{0, 0, .12}, matrix.Vec3{0, 0, .075}, matrix.Vec3ViewForward(), matrix.Vec3ViewForward(), true); !ok {
		t.Fatal("camera near plane reached wall before crossing")
	}
}

// Check that a cropped window keeps every onscreen point and that the
// offscreen lens still agrees with the original joint's rigid transform.
func TestPortalWindow(t *testing.T) {
	h, a, b := portalTestPair()
	p := engine.MustGetComponent[Portal](a)
	input, output := portalBasis(a), portalBasis(b)
	camera := h.PrimaryCamera()
	camera.SetProperties(66, .045, 500, 1280, 720)
	s := portalScreen{lens: portalLens{StandardCamera: cameras.NewDefaultCamera(768, 768)}}
	for _, pose := range []struct{ eye, to matrix.Vec3 }{
		{matrix.Vec3{0, .07, 6}, matrix.Vec3{}},
		{matrix.Vec3{.1, .08, .13}, matrix.Vec3{.1, .08, -1}},
		{matrix.Vec3{-.69, .03, .34}, matrix.Vec3{.18, .16, -1}},
		{matrix.Vec3{-.45, .02, .62}, matrix.Vec3{-1.22, .87, 0}},
	} {
		camera.SetPositionAndLookAt(pose.eye, pose.to)
		w := p.window(input, camera)
		if w.width <= 0 || w.height <= 0 || w.width > p.Width || w.height > p.Height {
			t.Fatalf("invalid window %+v", w)
		}
		if pose.eye[2] < .15 && (w.width >= .65 || w.height >= .6) {
			t.Fatalf("near crop ineffective %+v", w)
		}
		eye := input.coordinates(pose.eye)
		s.project(output, eye, w, 500)
		v := matrix.Mat4Multiply(s.lens.View(), s.lens.Projection())
		view := matrix.Mat4Multiply(camera.View(), camera.Projection())
		virtual := output.center.Add(output.emerge(eye))
		covered := 0
		for i := 0; i <= 40; i++ {
			for j := 0; j <= 40; j++ {
				x := p.Width * (matrix.Float(i)/40 - .5)
				y := p.Height * (matrix.Float(j)/40 - .5)
				world := matrix.Vec3{x, y, 0}
				q := matrix.Mat4MultiplyVec4(view, world.AsVec4())
				if q[3] <= 0 || matrix.Abs(q[0]) > q[3] || matrix.Abs(q[1]) > q[3] || q[2] < 0 {
					continue
				}
				covered++
				u, vv := (x-w.center[0])/w.width, (y-w.center[1])/w.height
				if matrix.Abs(u) > .5001 || matrix.Abs(vv) > .5001 {
					t.Fatalf("lost visible point %v at %v, crop %+v", world, pose.eye, w)
				}
				far := output.center.Add(output.emerge(world))
				beyond := virtual.Add(far.Subtract(virtual).Scale(8))
				clip := matrix.Mat4MultiplyVec4(v, beyond.AsVec4())
				portalNear(t, matrix.Vec3{clip[0] / clip[3], clip[1] / clip[3], 0}, matrix.Vec3{2 * u, -2 * vv, 0})
			}
		}
		if covered == 0 {
			t.Fatalf("no test rays for %v", pose.eye)
		}
	}
}

// Regress the thin strip of the original world that a partially contracted
// child could expose at the very last step of a crossing.
func TestPortalCropTransform(t *testing.T) {
	h, a, b := portalTestPair()
	for _, entry := range []*engine.Entity{a, b} {
		p := engine.MustGetComponent[Portal](entry)
		entry.Transform.SetScale(matrix.Vec3{p.Width, p.Height, 1})
		f := portalBasis(entry)
		s := portalScreen{}
		s.aperture.Initialize(h.WorkGroup())
		s.aperture.SetParent(&entry.Transform)
		s.aperture.SetRotation(matrix.Vec3Zero())
		for _, w := range []portalWindow{
			{center: matrix.Vec3{-.57, .11, 0}, width: .35, height: .21},
			{center: matrix.Vec3{.6, -.32, 0}, width: 1.2, height: 1.9},
			{width: p.Width, height: p.Height},
		} {
			s.fitWindow(p, w)
			wm := s.aperture.WorldMatrix()
			for _, x := range []matrix.Float{-.5, .5} {
				for _, y := range []matrix.Float{-.5, .5} {
					v := wm.TransformPoint(matrix.Vec3{x, y, 0})
					want := w.center.Add(matrix.Vec3{x * w.width, y * w.height, 0})
					portalNear(t, f.coordinates(v), want)
				}
			}
		}
		s.aperture.SetParent(nil)
	}
}

// Render visibility must be conservative. Sweep oblique rays through the
// aperture from different resolution cells and check the CPU clip planes.
func TestPortalFrustumCoverage(t *testing.T) {
	_, _, exit := portalTestPair()
	f := portalBasis(exit)
	lens := portalLens{StandardCamera: cameras.NewDefaultCamera(614, 768)}
	for _, distance := range []matrix.Float{1.5, 1.999, 2, 2.49, 3.75, 11.99} {
		for _, x := range []matrix.Float{-2.8, -1.7, -.622, -.62, -.618, .3, .6199, 1.7, 4.2} {
			for _, y := range []matrix.Float{-2.2, -.181, .09, .1799, .181, 1.7} {
				eye := matrix.Vec3{x, y, distance}
				lens.lookThrough(f, eye, 2.4, 3, 500)
				origin := f.center.Add(f.emerge(eye))
				for _, cx := range []matrix.Float{-1.2, 0, 1.2} {
					for _, cy := range []matrix.Float{-1.5, 0, 1.5} {
						edge := f.center.Add(f.emerge(matrix.Vec3{cx, cy, 0}))
						for _, depth := range []matrix.Float{distance + .006, distance + 1, 40, 499} {
							world := origin.Add(edge.Subtract(origin).Scale(depth / distance))
							for i, plane := range lens.frustum.Planes {
								if d := plane.Normal.Dot(world) + plane.Dot; d < -.001 {
									t.Fatalf("frustum clipped ray through (%g %g) with eye %v at %g on plane %d, gap %g", cx, cy, eye, depth, i, d)
								}
							}
						}
					}
				}
			}
		}
	}
}

func TestPortalWalkingCadence(t *testing.T) {
	h, a, b := portalTestPair()
	p := engine.MustGetComponent[Portal](a)
	p.DistantHz = 12
	cam := h.PrimaryCamera()
	cam.SetProperties(66, .045, 500, 1280, 720)
	in, out := portalBasis(a), portalBasis(b)
	for _, hz := range []int{30, 60, 144} {
		dt := matrix.Float(1) / matrix.Float(hz)
		s := portalScreen{live: true, lastExit: p.Exit, lens: portalLens{StandardCamera: cameras.NewDefaultCamera(614, 768)}}
		s.lastWindow = portalWindow{width: p.Width, height: p.Height}
		pos := matrix.Vec3{-.8, 0, 10}
		for _, axis := range []matrix.Vec3{matrix.Vec3Right(), matrix.Vec3ViewForward(), matrix.Vec3Right().Negative()} {
			for i := 0; i < hz/2; i++ {
				pos = pos.Add(axis.Scale(3.2 * dt))
				cam.SetPositionAndLookAt(pos, pos.Add(matrix.Vec3ViewForward()))
				eye := in.coordinates(pos)
				if !p.distant(in, cam) || !p.redraw(&s, in, cam, eye, dt) {
					t.Fatalf("held a distant moving doorway at %d Hz, eye %v", hz, eye)
				}
				s.project(out, eye, s.lastWindow, 500)
			}
		}
		count := 0
		for i := 0; i < hz; i++ {
			if p.redraw(&s, in, cam, in.coordinates(pos), dt) {
				count++
			}
		}
		if count < 11 || count > 12 {
			t.Fatalf("stationary rate %d at %d Hz", count, hz)
		}
		s.phase = 0
		p.Walkable = false
		if p.redraw(&s, in, cam, in.coordinates(pos).Add(matrix.Vec3Right()), dt) {
			t.Fatal("distant spout lost its budget")
		}
		p.Walkable = true
	}
}
