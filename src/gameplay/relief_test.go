package gameplay

import (
	"os"
	"path/filepath"
	"testing"

	"kaijuengine.com/engine/motion/motiondoc"
)

func TestReliefParameters(t *testing.T) {
	// These are actual authorable source files. Catch a renamed input before
	// a designer carries a non-working map all the way to a browser export.
	names := []string{"FirstSpring", "Downstroke", "Penumbra", "CommonMain"}
	for channel, name := range names {
		t.Run(name, func(t *testing.T) {
			data, err := os.ReadFile(filepath.Join("..", "..", "Content", "Maps", name+".kmotion"))
			if err != nil {
				t.Fatal(err)
			}
			for _, r := range []gaugeReading{
				{near: 1, outlet: 2},
				{near: .5, far: .33, source: 1, outlet: 2, shortcut: true, left: -90, right: 135},
				{near: 1, far: 1, source: 1, outlet: 1, shortcut: true, aligned: true, latched: true},
				{source: 2, outlet: 0, left: -359.99, right: 359.99},
			} {
				asset, err := motiondoc.CompileAsset(data, nil, r.diagram(channel, .995))
				if err != nil {
					t.Fatalf("reading %+v: %v", r, err)
				}
				asset.Canvas.Close()
			}
		})
	}
}

func TestReliefIndications(t *testing.T) {
	for _, test := range []struct {
		channel int
		reading gaugeReading
		expect  map[string]float64
	}{
		{0, gaugeReading{near: 1, outlet: 2}, map[string]float64{"SourceSwallow": 1, "OutletBee": 1, "East": 1, "Busy": 0, "Joint": 0}},
		{0, gaugeReading{near: 1, source: 1, outlet: 2, shortcut: true}, map[string]float64{"SourceRam": 1, "OutletBee": 1, "East": 0, "Busy": 1, "Joint": .28}},
		{0, gaugeReading{near: 1, source: 1, outlet: 1, shortcut: true, latched: true}, map[string]float64{"SourceRam": 1, "OutletRam": 1, "Near": 0, "Busy": 0, "Joint": 1}},
		{1, gaugeReading{source: 2}, map[string]float64{"Busy": 1, "Shallow": 0, "Drop": 0, "Lower": 0}},
		{1, gaugeReading{near: 1, far: .875, source: 1}, map[string]float64{"Drop": 0, "Lower": 1, "Far": .875, "Joint": 0, "Shallow": 1}},
		{1, gaugeReading{near: .25, source: 0, shortcut: true}, map[string]float64{"Drop": .25, "Lower": 0, "Joint": 0}},
		{2, gaugeReading{near: 1, far: .48, shortcut: true, right: 135}, map[string]float64{"East": 1, "West": 0, "Aligned": 0, "RightRotation": 135}},
		{2, gaugeReading{near: 1, far: 1, shortcut: true, aligned: true}, map[string]float64{"East": 1, "West": 1, "Aligned": 1, "Latch": 0}},
	} {
		out := test.reading.diagram(test.channel, .995)
		for key, want := range test.expect {
			if out[key] != want {
				t.Errorf("channel %d %s got %v, want %v", test.channel, key, out[key], want)
			}
		}
	}
}
