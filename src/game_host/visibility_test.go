package game_host

import (
	"testing"

	"kaijuengine.com/engine/geometry"
	"kaijuengine.com/matrix"
)

// For a box behind one rectangle all eight rays must hit the rectangle.
func TestStoneCone(t *testing.T) {
	var m masonry
	m.eye = matrix.Vec3{5, 6, -5}
	m.n = 1
	for z := 0; z < 3; z++ {
		x := (z + 1) % 3
		y := (z + 2) % 3
		for _, sign := range []matrix.Float{1, -1} {
			for _, left := range []matrix.Float{-1.45, -.4, .32} {
				m.planes[0] = stoneCone{z, x, y, sign, 3.04, left, left + .84, -.38, .18, 1}
				for i := 0; i < 20000; i++ {
					c := m.eye
					c[x] += matrix.Float(i%41-20) * .36
					c[y] += matrix.Float((i/41)%23-11) * .24
					c[z] += sign * matrix.Float(i/(41*23)-4) * .58
					e := matrix.Vec3{.2, .18, .15}
					b := geometry.NewAABB(c, e)
					if m.IsInView(b) {
						continue
					}
					for j := 0; j < 8; j++ {
						q := c.Subtract(m.eye)
						for k := 0; k < 3; k++ {
							if j&(1<<k) != 0 {
								q[k] += e[k]
							} else {
								q[k] -= e[k]
							}
						}
						d := q[z] * sign
						if d < 3 || q[x]/d < left || q[x]/d > left+.84 || q[y]/d < -.38 || q[y]/d > .18 {
							t.Fatalf("partial occlusion rejected %v with plane %v", b, m.planes[0])
						}
					}
				}
			}
		}
	}
}
