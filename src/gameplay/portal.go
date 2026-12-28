package gameplay

import (
	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
)

// Portal lives directly on the textured aperture. Local +Z looks out of
// the arch. Width and Height are its full clear dimensions in world metres.
//
//kaiju:component byw.portal
type Portal struct {
	Exit      engine.EntityId `field:"Exit" tip:"Paired aperture. Clear this to seal the joint."`
	Walkable  bool            `field:"Walkable" tip:"Permit people as well as loose objects."`
	Width     matrix.Float    `field:"Width" default:"2.4" clamp:"0.05,20" tip:"Width of opening in metres."`
	Height    matrix.Float    `field:"Height" default:"3" clamp:"0.05,20" tip:"Height of opening in metres."`
	Range     matrix.Float    `field:"Range" default:"28" clamp:"1,150" tip:"Maximum live view distance in metres."`
	Pixels    int             `field:"Pixels" default:"384" clamp:"64,1024" tip:"Upper bound for the longer axis of the destination view."`
	Slot      int             `field:"Slot" default:"0" clamp:"0,7" tip:"Zero-based Material Studio image slot."`
	Clearance matrix.Float    `field:"Clearance" default:"0.16" clamp:"0,0.5" tip:"Clearance from the jambs for a person."`
	DistantHz matrix.Float    `field:"DistantHz" default:"24" clamp:"0,120" tip:"Desktop redraw limit for small views. Walkable doors track every step. Zero tracks every frame."`
	screen    *portalScreen
	failed    bool
}

type portalFrame struct {
	center, right, up, front matrix.Vec3
}

func portalBasis(e *engine.Entity) portalFrame {
	m := e.Transform.WorldMatrix()
	x := m.Right().Normal()
	// Remove any shear inherited from rescaled parents before rotating velocities.
	z := x.Cross(m.Up()).Normal()
	return portalFrame{e.Transform.WorldPosition(), x, z.Cross(x), z}
}

func (f portalFrame) coordinates(v matrix.Vec3) matrix.Vec3 {
	v = v.Subtract(f.center)
	return matrix.Vec3{v.Dot(f.right), v.Dot(f.up), v.Dot(f.front)}
}

// A half turn about local Y maps inbound to outbound, with no reflection.
// The same rigid transform maps both the virtual camera and loose bodies.
func (f portalFrame) emerge(local matrix.Vec3) matrix.Vec3 {
	return f.right.Scale(-local[0]).Add(f.up.Scale(local[1])).Subtract(f.front.Scale(local[2]))
}
func (f portalFrame) rotateTo(out portalFrame, v matrix.Vec3) matrix.Vec3 {
	return out.emerge(matrix.Vec3{v.Dot(f.right), v.Dot(f.up), v.Dot(f.front)})
}

// PortalCross sweeps the eye of a walking person or the centre of a loose body.
// prev and pos are consecutive simulation positions. Crossing preserves the
// remaining portion of the step even for a fast body. An outgoing step can
// never re-trigger the receiving aperture.
func PortalCross(h *engine.Host, entry *engine.Entity, prev, pos, forward, velocity matrix.Vec3, person bool) (matrix.Vec3, matrix.Vec3, matrix.Vec3, bool) {
	if entry == nil || !entry.IsActive() {
		return pos, forward, velocity, false
	}
	p, ok := engine.GetComponent[Portal](entry)
	if !ok || p.Exit == "" || person && !p.Walkable {
		return pos, forward, velocity, false
	}
	exit := h.EntityById(p.Exit)
	if exit == nil || exit == entry || !exit.IsActive() {
		return pos, forward, velocity, false
	}
	q, ok := engine.GetComponent[Portal](exit)
	if !ok || person && !q.Walkable {
		return pos, forward, velocity, false
	}
	in, out := portalBasis(entry), portalBasis(exit)
	a, b := in.coordinates(prev), in.coordinates(pos)
	// The eye's near plane reaches the aperture before its centre does.
	// Sweep that plane so there is no frame looking through the back wall.
	reach := matrix.Float(0)
	if person {
		reach = min(.18, matrix.Float(h.PrimaryCamera().NearPlane())*2+.004)
	}
	if a[2] <= 0 || b[2] > reach || b[2] >= a[2] {
		return pos, forward, velocity, false
	}
	hit := a.Add(b.Subtract(a).Scale(max(0, a[2]-reach) / (a[2] - b[2])))
	clearance := matrix.Float(0)
	if person {
		// Upright sockets permit a comfortable yaw turn, never a roll or pitch flip.
		if in.up.Y() < .999 || out.up.Y() < .999 {
			return pos, forward, velocity, false
		}
		clearance = max(p.Clearance, q.Clearance)
	}
	if matrix.Abs(hit[0])+clearance > min(p.Width, q.Width)*.5 || matrix.Abs(hit[1])+clearance > min(p.Height, q.Height)*.5 {
		return pos, forward, velocity, false
	}
	b[2] = min(-.002, b[2])
	if person {
		b[2] = min(-max(.08, reach+.01), b[2])
		b[1] += (p.Height - q.Height) * .5
	}
	return out.center.Add(out.emerge(b)), in.rotateTo(out, forward), in.rotateTo(out, velocity), true
}
