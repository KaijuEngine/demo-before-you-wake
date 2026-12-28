package gameplay

import (
	"kaijuengine.com/matrix"
	"testing"
)

func TestPlayerJointLook(t *testing.T) {
	p := &Player{WalkSpeed: 3.2}
	for _, dir := range []matrix.Vec3{{0, 0, -1}, {-1, 0, 0}, {1, 0, 0}, {0, 0, 1}, {.2, .6, -.5}} {
		p.Look(dir)
		if !matrix.Vec3Approx(p.Forward(), dir.Normal()) {
			t.Errorf("look through exit %v became %v", dir, p.Forward())
		}
		flat := matrix.Vec3{dir[0], 0, dir[2]}.Normal()
		if !matrix.Vec3Approx(p.translation(0, 1, .5), flat.Scale(1.6)) {
			t.Errorf("inclined look changed walking velocity %v", p.translation(0, 1, .5))
		}
		if d := p.translation(1, 1, 1).Length(); matrix.Abs(d-p.WalkSpeed) > .00001 {
			t.Errorf("diagonal speed %v", d)
		}
		if d := p.translation(1, 0, 1).Dot(flat); matrix.Abs(d) > .00001 {
			t.Errorf("strafe not orthogonal %v", d)
		}
	}
}

func TestPlayerReplayConsumedOnce(t *testing.T) {
	p := &Player{replay: true}
	if !p.TakeReplay() || p.TakeReplay() {
		t.Fatal("replay trigger not consumed")
	}
}
