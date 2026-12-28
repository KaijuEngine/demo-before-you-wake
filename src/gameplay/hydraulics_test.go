package gameplay

import (
	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
	"testing"
)

func TestCatchEnergy(t *testing.T) {
	for _, h := range []matrix.Float{6.10, 8} {
		for _, fps := range []int{20, 30, 60, 120} {
			host, a, b := portalTestPair()
			a.Transform.SetPosition(matrix.Vec3{-14.4, 6.4 - h, -8.45})
			a.Transform.SetRotation(matrix.Vec3{-90, 0, 0})
			b.Transform.SetPosition(matrix.Vec3{-16, 5.98, -10.88})
			b.Transform.SetRotation(matrix.Vec3{-90, 50, 90})
			target := matrix.Vec3{-7.56, 9.26, -10.88}
			c := host.NewEntity()
			host.SetEntityId(c, "target")
			engine.AddComponent(c, Device{Role: "catch", Radius: .63, Energy: 510, home: target})
			ball := host.NewEntity()
			ball.Transform.SetPosition(a.Transform.WorldPosition().Add(matrix.Vec3{0, h, 0}))
			w := &Watch{Gravity: 9.81, host: host, by: map[string]*Device{"weight": {e: ball, Mate: c.Id(), Mass: 12, home: matrix.Vec3{-10, 5.46, -4.4}}, "shaftend0": {e: a}, "select": {}}}
			w.flight = 1
			minDist := matrix.Float(100)
			for i := 0; i < 4*fps; i++ {
				w.ballistic(1 / matrix.Float(fps))
				minDist = min(minDist, ball.Transform.WorldPosition().Subtract(target).Length())
				if w.flight >= 3 || w.bridge {
					break
				}
			}
			if w.bridge != (h == 8) {
				t.Errorf("h %v Hz %d angle %v closest %v pos %v", h, fps, portalBasis(b).front, minDist, ball.Transform.WorldPosition())
			}
		}
	}
}

func TestTwoPressureBells(t *testing.T) {
	for _, fps := range []int{15, 20, 30, 60, 120} {
		for _, trial := range []struct {
			name                  string
			balance, east, bypass bool
			gap                   matrix.Float
			sync                  bool
		}{
			{"west only", false, false, false, 0, false},
			{"east only", true, true, true, 0, false},
			{"late", true, false, false, 0, false},
			{"outside detent", true, false, true, .28, false},
			{"leading within detent", true, false, true, -.19, true},
			{"shortened", true, false, true, .08, true},
		} {
			w := Watch{Short: 2.8, Long: 5.2, Bypass: 2.8 + trial.gap, Tolerance: .26}
			w.by = map[string]*Device{}
			for _, k := range []string{"bellA", "bellB", "prime", "select", "shaft0", "shaft1", "branch", "return", "door", "beamDial", "weight"} {
				w.by[k] = &Device{}
			}
			host, a, b := portalTestPair()
			w.host = host
			for _, k := range []string{"lens", "inlet", "home", "pitch", "shaftend0", "shaftend1"} {
				w.by[k] = &Device{e: a}
			}
			for _, k := range []string{"projector", "outlet", "recovery"} {
				w.by[k] = &Device{e: b}
			}
			w.cradled = trial.balance
			w.shortened = trial.bypass
			w.eastOnly = trial.east
			w.pulse = .001
			for range 7 * fps {
				w.pulses(1 / matrix.Float(fps))
			}
			if w.pulse != 0 || w.sync != trial.sync || w.first == trial.east || w.second != (trial.balance || trial.east) {
				t.Errorf("%s @ %d Hz: %v %v %v", trial.name, fps, w.sync, w.first, w.second)
			}
		}
	}
}
