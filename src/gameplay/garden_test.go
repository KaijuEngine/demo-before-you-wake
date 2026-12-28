package gameplay

import "testing"

func TestGardenReach(t *testing.T) {
	for _, example := range []struct {
		radius, limit int
		quality       int
		visible, want bool
	}{
		{16, 16, 0, false, true}, {17, 16, 0, true, true}, {17, 16, 0, false, false},
		{30, 16, 1, true, false}, {30, 16, 2, true, true}, {200, 0, 0, false, true},
	} {
		if gardenDraw(float32(example.radius*example.radius), float32(example.limit), example.quality, example.visible) != example.want {
			t.Error(example)
		}
	}
}
