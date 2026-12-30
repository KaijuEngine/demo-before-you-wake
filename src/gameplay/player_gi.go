package gameplay

import "kaijuengine.com/rendering/lighting"

// Capabilities are captured once at Stage load. Disabling sampling keeps the
// probe field resident, so resuming baked lighting needs no disk access.
type giOptions struct {
	baked, live, software bool
}

func (g giOptions) canSwitch() bool { return g.baked && g.live }

func (g giOptions) useLive(preferLive bool) bool {
	return g.live && (preferLive || !g.baked)
}

func (g giOptions) label(preferLive bool) string {
	switch {
	case g.useLive(preferLive):
		return "Real-time"
	case g.baked:
		return "Baked"
	default:
		return "N/A"
	}
}

// Start each change from the authored profile so changing quality restores
// the artist's other ray effects without enabling both sources of bounce.
func (g giOptions) apply(profile *lighting.Profile, preferLive bool, quality int) {
	live := g.useLive(preferLive)
	profile.BakedGI.Enabled = g.baked && !live
	r := &profile.RayTracing
	giOnly := !r.Enabled || quality < 2 || g.software
	if live && (r.Quality == "" || r.Quality == "off") {
		*r, _ = lighting.RayTracingPreset("medium")
	}
	r.GlobalIllumination = live
	if giOnly {
		r.Enabled = false
		r.Reflections, r.ContactShadows, r.AmbientOcclusion = false, false, false
		r.DirectionalShadows, r.LocalShadows = false, false
	}
	if live {
		r.Enabled = true
		if g.software {
			r.Backend = lighting.RayBackendAuto
			r.Foliage = false
		}
	}
}

// Use analytic sky reflections on WebGPU when there are no authored maps.
// This permits vertex-only probe sampling without discarding an artist's
// global map or enabled local overrides.
func applyWebReflections(r *lighting.Reflections) {
	if !r.Enabled || r.Map != "" {
		return
	}
	for i := range r.Probes {
		if p := &r.Probes[i]; p.Radius > 0 && p.Map != "" {
			return
		}
	}
	r.Enabled = false
}
