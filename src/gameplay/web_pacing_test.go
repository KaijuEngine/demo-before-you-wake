package gameplay

import "testing"

func TestBrowserPacing(t *testing.T) {
	p := Player{Quality: 2}
	for _, dt := range []float64{0, .9, .12, .08, .02, .01, .02, .02, .0334, .02, .029, .031} {
		if p.web.observe(dt) {
			t.Fatal("dropped quality after isolated stalls")
		}
	}
	for i := 0; i < 10; i++ {
		if p.web.observe(.06) != (i == 9) {
			t.Fatal("missed sustained overload")
		}
	}
	if p.Quality != 2 || p.renderQuality() != 0 {
		t.Fatal("changed user preference")
	}
	p.web.manual = true
	if p.renderQuality() != 2 || p.web.observe(.07) {
		t.Fatal("manual quality ignored")
	}
}

func TestSlowBrowserStartup(t *testing.T) {
	var w webPacing
	for i, dt := range []float64{.09, .085, .10, .08, .025, .09, .08, .12, .11, .09} {
		if w.observe(dt) != (i == 9) {
			t.Fatalf("unexpected fallback at sample %d", i)
		}
	}
	if !w.limited || w.observe(.12) {
		t.Fatal("expected a single switch")
	}
}
