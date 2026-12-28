package gameplay

import (
	"testing"

	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
)

func TestShutterRegistration(t *testing.T) {
	host := engine.NewHost("Shutter geometry", nil, nil)
	lamp, l, r, wall := host.NewEntity(), host.NewEntity(), host.NewEntity(), host.NewEntity()
	lamp.Transform.SetPosition(matrix.Vec3{10, 2.45, -30})
	l.Transform.SetPosition(matrix.Vec3{10, 2.45, -32})
	r.Transform.SetPosition(matrix.Vec3{10, 2.45, -33})
	wall.Transform.SetPosition(matrix.Vec3{10, 2.45, -36.5})
	l.Transform.SetScale(matrix.Vec3One().Scale(.72))
	r.Transform.SetScale(matrix.Vec3One().Scale(1.08))
	check := func(tol matrix.Float, want bool) {
		t.Helper()
		if got := aligned(lamp, l, r, wall, tol); got != want {
			t.Fatalf("got %v for tolerance %.3f, want %v", got, tol, want)
		}
	}
	// Exactly one registered orientation for any pair of thirty-degree detents.
	for i := range 12 {
		for j := range 12 {
			l.Transform.SetRotation(matrix.Vec3{0, 0, matrix.Float(30 * i)})
			r.Transform.SetRotation(matrix.Vec3{0, 0, matrix.Float(30 * j)})
			if got := aligned(lamp, l, r, wall, .18); got != (i == 0 && j == 0) {
				t.Fatalf("detents %d and %d evaluated to %t", i, j, got)
			}
		}
	}
	l.Transform.SetRotation(matrix.Vec3Zero())
	r.Transform.SetRotation(matrix.Vec3Zero())
	check(.001, true)
	// At a projected radius of 2.34 m, a 5 degree turn moves a wing tip
	// 0.176 m while 6 degrees moves it 0.211 m.
	for _, shutter := range []*engine.Entity{l, r} {
		shutter.Transform.SetRotation(matrix.Vec3{0, 0, 5})
		check(.18, true)
		check(.16, false)
		shutter.Transform.SetRotation(matrix.Vec3{0, 0, -6})
		check(.18, false)
		shutter.Transform.SetRotation(matrix.Vec3{0, 0, 120})
		check(.18, false)
		shutter.Transform.SetRotation(matrix.Vec3{0, 0, 360})
		check(.001, true)
	}
	l.Transform.SetPosition(matrix.Vec3{10.1, 2.45, -32})
	check(.18, false)
	l.Transform.SetPosition(matrix.Vec3{10, 2.45, -34})
	check(.18, false)
	l.Transform.SetScale(matrix.Vec3One().Scale(1.44))
	check(.001, true)
	wall.Transform.SetPosition(matrix.Vec3{10, 2.45, -33})
	check(.18, false)
	wall.Transform.SetPosition(matrix.Vec3{10, 2.45, -36.5})
	lamp.Transform.SetPosition(matrix.Vec3{10, 2.45, -35})
	check(.18, false)
	if aligned(nil, l, r, wall, .18) {
		t.Fatal("missing light solved the pattern")
	}
}
