package gameplay

import (
	"kaijuengine.com/matrix"
	"testing"
)

func TestTileIndicatesPhysicalArrivals(t *testing.T) {
	before := gauges
	defer func() { gauges = before }()
	tests := []struct {
		near, far                             matrix.Float
		join, latched                         bool
		short, long, link, left, right, latch float64
	}{
		{.625, .25, false, false, .625, .25, 0, 0, 0, 0},
		{1, .5, false, false, 1, .5, 0, 1, 0, 0},
		{0, 1, true, false, 0, 0, 1, 0, 1, 0},
		{-2, 1.2, false, false, 0, 1, 0, 0, 1, 0},
		{0, 0, true, true, 1, 0, 1, 1, 1, 1},
	}
	for _, tt := range tests {
		Flow(3, tt.near, tt.far, tt.join, tt.latched)
		view := gauges[3].display(.995)
		for key, want := range map[string]float64{"Near": tt.short, "Far": tt.long, "Joint": tt.link, "East": tt.left, "West": tt.right, "Latch": tt.latch} {
			if view[key] != want {
				t.Errorf("input %+v %s got %v want %v", tt, key, view[key], want)
			}
		}
	}
}

func TestMistAlternatesAndResets(t *testing.T) {
	before := air
	defer func() { air = before }()
	for _, on := range []bool{false, true, false} {
		Weather(on, on, on, false)
		for cue, want := range map[string]bool{"pollen": true, "intake": true, "wheel": on, "spray": on, "basin": !on, "spout": !on, "dust": on, "seeds": on} {
			m := SanctuaryAir{Cue: cue}
			if m.requested() != want {
				t.Errorf("%s emission must be %v", cue, want)
			}
		}
	}
}
