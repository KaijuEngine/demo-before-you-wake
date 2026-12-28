package game_host

import (
	"game/gameplay"
	"kaijuengine.com/engine"
	"kaijuengine.com/engine/geometry"
	"kaijuengine.com/engine/stages"
	"kaijuengine.com/matrix"
)

// The box at the core of each closed stone mesh is continuous under the
// individual bricks and tesserae. See tools/stone.py. Test a rectangle
// inside that core. Arches, openings, moving mechanisms and plantings
// never contribute blockers. Only the main eye uses this extra culler.
const stoneCore = "01a2b67c-2ddf-7fd4-93dd-678b62fbb22a#mesh="
const stoneGlaze = "01a2b67b-524a-72b2-9200-31e0371b477b"

type stoneBlock struct {
	id             engine.EntityId
	e              *engine.Entity
	model          matrix.Mat4
	center, extent matrix.Vec3
	axis           int
	floor          bool
	offset         matrix.Float
}

type masonry struct {
	blocks  []stoneBlock
	eye     matrix.Vec3
	planes  [20]stoneCone
	n       int
	changed bool
}

func (m *masonry) collect(items []stages.EntityDescription) {
	for i := range items {
		s := &items[i]
		m.collect(s.Children)
		if s.Id == "" || s.Material != stoneGlaze {
			continue
		}
		b := stoneBlock{id: engine.EntityId(s.Id)}
		switch s.Mesh {
		case stoneCore + "wall", stoneCore + "repair":
		case stoneCore + "coffer":
			b.floor = true
			b.offset = -.069
		case stoneCore + "paving", stoneCore + "mosaic":
			b.floor = true
			b.offset = -.186
		default:
			continue
		}
		m.blocks = append(m.blocks, b)
	}
}

func (b *stoneBlock) measure() bool {
	e := b.e
	if e == nil || e.ShaderData() == nil {
		return false
	}
	if _, dynamic := engine.GetComponent[gameplay.Device](e); dynamic {
		return false
	}
	b.model = e.Transform.WorldMatrix()
	c := matrix.Vec3{0, b.offset, 0}
	b.center = b.model.TransformPoint(c)
	// Only axis-aligned slabs are used. Ignore thin or sheared transforms.
	axisMask := 0
	for _, i := range []int{0, 1, 2} {
		if (b.floor && i == 1) || (!b.floor && i == 2) {
			continue
		}
		p := c
		p[i] += 2.35
		v := matrix.Vec3Abs(b.model.TransformPoint(p).Subtract(b.center))
		prevMask := axisMask
		for j, a := range v {
			if a <= .0001 {
				continue
			}
			if a < .8 || axisMask != prevMask || axisMask&(1<<j) != 0 {
				return false
			}
			axisMask |= 1 << j
			b.extent[j] = a
		}
	}
	switch axisMask {
	case 3:
		b.axis = 2
	case 5:
		b.axis = 1
	case 6:
		b.axis = 0
	default:
		return false
	}
	return true
}

func (m *masonry) attach(h *engine.Host, stage stages.LoadResult) {
	if len(m.blocks) == 0 || len(stage.Roots) == 0 {
		return
	}
	v, ok := h.RenderViews.Default()
	if !ok {
		return
	}
	keep := m.blocks[:0]
	for _, b := range m.blocks {
		b.e = stage.EntitiesById[b.id]
		if b.measure() {
			keep = append(keep, b)
		}
	}
	m.blocks = keep
	if len(keep) == 0 {
		return
	}
	v.SetWorldVisibility(m)
	tick := h.LateUpdater.AddUpdate(func(float64) {
		c := h.PrimaryCamera()
		m.prepare(c.Position(), c.Frustum())
	})
	stage.Roots[0].OnDestroy.Add(func() {
		h.LateUpdater.RemoveUpdate(&tick)
		v.SetWorldVisibility(nil)
		m.blocks = nil
	})
}

type stoneCone struct {
	z, x, y                                       int
	sign, depth, left, right, bottom, top, weight matrix.Float
}

func (m *masonry) prepare(eye matrix.Vec3, f geometry.Frustum) {
	oldCount := m.n
	m.changed = m.eye != eye
	m.eye = eye
	m.n = 0
	for i := range m.blocks {
		b := &m.blocks[i]
		if b.e.IsDestroyed() || !b.e.IsActive() || b.e.Transform.WorldMatrix() != b.model {
			continue
		}
		box := geometry.NewAABB(b.center, b.extent)
		if !box.IntersectsFrustum(f) {
			continue
		}
		z := b.axis
		x := (z + 1) % 3
		y := (z + 2) % 3
		delta := b.center.Subtract(eye)
		d := matrix.Abs(delta[z])
		if d < .55 {
			continue
		}
		r2 := delta.LengthSquared()
		half := b.extent
		weight := half[x] * half[y] * d / (r2 * matrix.Sqrt(r2))
		if weight < .001 {
			continue
		}
		k := m.n
		if k == len(m.planes) {
			k = 0
			for j := 1; j < len(m.planes); j++ {
				if m.planes[j].weight < m.planes[k].weight {
					k = j
				}
			}
			if weight <= m.planes[k].weight {
				continue
			}
		} else {
			m.n++
		}
		cone := stoneCone{z, x, y, delta[z] / d, d + .04, (delta[x] - half[x]) / d, (delta[x] + half[x]) / d, (delta[y] - half[y]) / d, (delta[y] + half[y]) / d, weight}
		m.changed = m.changed || m.planes[k] != cone
		m.planes[k] = cone
	}
	m.changed = m.changed || oldCount != m.n
}

func (m *masonry) ViewChanged() bool { return m.changed }
func (m *masonry) IsInView(box geometry.AABB) bool {
	delta := box.Center.Subtract(m.eye)
	half := box.Extent
	// Entirely inside one blocking pyramid and beyond its base. Testing
	// the support point on every plane is equivalent to checking all eight
	// corners. Never infer occlusion by combining separate blockers.
	for i := 0; i < m.n; i++ {
		p := &m.planes[i]
		d := p.sign * delta[p.z]
		r := half[p.z] + .06
		if d-r <= p.depth {
			continue
		}
		x, u := delta[p.x], half[p.x]+.06
		if x-u <= d*p.left+r*matrix.Abs(p.left) || x+u >= d*p.right-r*matrix.Abs(p.right) {
			continue
		}
		y, v := delta[p.y], half[p.y]+.06
		if y-v > d*p.bottom+r*matrix.Abs(p.bottom) && y+v < d*p.top-r*matrix.Abs(p.top) {
			return false
		}
	}
	return true
}
