package gameplay

import (
	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
)

// aligned projects the brass cut edges onto the wall through a point
// filament. The wall centre is the valve. Its X and Y axes carry the
// upright ceramic pattern. Tolerance is measured there, in metres.
// Call at detents, before turning the handle. No render state is sampled.
func aligned(lamp, left, right, wall *engine.Entity, tolerance matrix.Float) bool {
	if lamp == nil || left == nil || right == nil || wall == nil || !(tolerance >= 0) {
		return false
	}
	source := lamp.Transform.WorldPosition()
	centre := wall.Transform.WorldPosition()
	plane := wall.Transform.WorldMatrix()
	x := plane.Right().Normal()
	n := x.Cross(plane.Up()).Normal()
	y := n.Cross(x)
	depth := centre.Subtract(source).Dot(n)
	if matrix.Abs(depth) < .001 {
		return false
	}

	// Corresponding vertices on each half of tools/machines.py shutter().
	// Include the inner diamond, wing tip, fork and the two ends of the seam.
	pins := [...]matrix.Vec2{{0, 0}, {-.013, .256}, {.751, .42}, {.286, -.543}, {-.013, -.327}, {.126, 0}}
	masks := [2]matrix.Mat4{left.Transform.WorldMatrix(), right.Transform.WorldMatrix()}
	var projected [2][len(pins)]matrix.Vec3
	var radius matrix.Float
	for i, m := range masks {
		side := matrix.Float(2*i - 1)
		for j, pin := range pins {
			ray := m.TransformPoint(matrix.Vec3{side * pin[0], pin[1], 0}).Subtract(source)
			// Never project beyond either endpoint.
			fraction := ray.Dot(n) / depth
			if !(fraction > 0 && fraction < 1) {
				return false
			}
			projected[i][j] = source.Add(ray.Scale(1 / fraction)).Subtract(centre)
		}
		// Either shutter may be repositioned or resized. A successful pair
		// must agree in projected scale, so compare against a common radius.
		radius += projected[i][2].Subtract(projected[i][0]).Length() / (2 * pins[2].Length())
	}
	if !(radius > tolerance) {
		return false
	}
	for i, points := range projected {
		side := matrix.Float(2*i - 1)
		for j, v := range points {
			pin := pins[j]
			target := x.Scale(side * pin[0] * radius).Add(y.Scale(pin[1] * radius))
			if !(v.Subtract(target).Length() <= tolerance) {
				return false
			}
		}
	}
	return true
}
