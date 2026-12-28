package gameplay

import (
	"kaijuengine.com/matrix"
	"testing"
)

func TestBobSettlesAfterWalk(t *testing.T) {
	for _, hz := range []int{30, 60, 90, 144, 240} {
		dt := matrix.Float(1) / matrix.Float(hz)
		for _, walk := range []int{3, 10, 32, 51, 104} {
			p := new(Player)
			for range walk {
				p.updateBob(3.2*dt, dt)
			}
			if p.bob == 0 {
				t.Fatal("walking lost the head bob")
			}
			for i := 1; i <= hz; i++ {
				prev := p.bob
				p.updateBob(0, dt)
				if p.bob*prev < 0 || matrix.Abs(p.bob) > matrix.Abs(prev) || (matrix.Float(i)*dt >= .1 && p.bob != 0) {
					t.Fatalf("%dHz, tick %d after %d steps: %g -> %g", hz, i, walk, prev, p.bob)
				}
			}
			p.updateBob(.03, dt)
			p.ReducedMotion = true
			p.updateBob(0, dt)
			p.ReducedMotion = false
			p.updateBob(0, dt)
			if p.bob != 0 {
				t.Fatal("stale motion after toggling Reduced Motion")
			}
		}
	}
}
