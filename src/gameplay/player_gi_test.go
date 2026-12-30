package gameplay

import (
	"testing"

	"kaijuengine.com/rendering/lighting"
)

func TestDiffuseLighting(t *testing.T) {
	rays, err := lighting.RayTracingPreset("advanced")
	if err != nil {
		t.Fatal(err)
	}
	rays.Reflections = true
	for _, tc := range []struct {
		name    string
		options giOptions
		live    bool
		want    string
	}{
		{"default", giOptions{baked: true, live: true}, false, "Baked"},
		{"toggle", giOptions{baked: true, live: true}, true, "Real-time"},
		{"unsupported", giOptions{baked: true}, true, "Baked"},
		{"no field", giOptions{live: true}, false, "Real-time"},
		{"software", giOptions{baked: true, live: true, software: true}, true, "Real-time"},
		{"web", giOptions{baked: true}, false, "Baked"},
		{"web capacity fallback", giOptions{}, true, "N/A"},
	} {
		t.Run(tc.name, func(t *testing.T) {
			for quality := 0; quality <= 2; quality++ {
				p := lighting.Profile{RayTracing: rays}
				tc.options.apply(&p, tc.live, quality)
				r := p.RayTracing
				if err := r.Validate(); err != nil {
					t.Fatal(err)
				}
				if tc.options.label(tc.live) != tc.want || p.BakedGI.Enabled != (tc.want == "Baked") || (r.Enabled && r.GlobalIllumination) != (tc.want == "Real-time") {
					t.Fatalf("quality %d, baked %v, rays %+v", quality, p.BakedGI.Enabled, r)
				}
				if r.Reflections != (quality == 2 && !tc.options.software) {
					t.Fatalf("unexpected reflections at quality %d", quality)
				}
			}
		})
	}
}

func TestWebReflections(t *testing.T) {
	for _, tc := range []struct {
		name                                 string
		enabled, global, local, active, want bool
	}{
		{"sky only", true, false, false, false, false},
		{"global", true, true, false, false, true},
		{"local", true, false, true, true, true},
		{"disabled local", true, false, true, false, false},
		{"empty local", true, false, false, true, false},
		{"disabled profile", false, true, true, true, false},
	} {
		t.Run(tc.name, func(t *testing.T) {
			r := lighting.Reflections{Enabled: tc.enabled}
			if tc.global {
				r.Map = "sky"
			}
			last := &r.Probes[len(r.Probes)-1]
			if tc.local {
				last.Map = "bath"
			}
			if tc.active {
				last.Radius = 3
			}
			want := r
			want.Enabled = tc.want
			applyWebReflections(&r)
			if r != want {
				t.Fatalf("unexpected web reflection settings: %+v", r)
			}
		})
	}
}
