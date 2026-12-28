package game_host

import (
	"log/slog"
	"runtime"
	"runtime/debug"

	"kaijuengine.com/build"
	"kaijuengine.com/engine"
	"kaijuengine.com/engine/effects"
	"kaijuengine.com/engine/stages"
	stageFX "kaijuengine.com/engine_entity_data/engine_entity_data_effect"
	"kaijuengine.com/rendering"
)

// The small cameras in the joints see the authored stream meshes. Reserve
// individual motes and droplets for the main camera. Varying the particle
// count in a preceding pass shifts storage offsets for the entire next view.
const nearParticles rendering.RenderLayerMask = 1 << 18

type nearEffect struct{ stageFX.EffectEntityData }

func (n nearEffect) Init(entity *engine.Entity, h *engine.Host) {
	plan, err := effects.Load(h, string(n.Id))
	if err != nil {
		slog.Error("loading near effect", "id", n.Id, "error", err)
		return
	}
	b, err := effects.NewBudgeted(h, plan, effects.Budget{RenderLayer: nearParticles})
	if err != nil {
		slog.Error("reserving near effect", "id", n.Id, "error", err)
		return
	}
	stageFX.ApplyOverrides(plan, b, n.Parameters)
	b.Attach(entity)
	entity.OnDestroy.Add(b.Close)
	entity.AddNamedData("Effect", b)
}

func configureParticleLayers(items []stages.EntityDescription) {
	for i := range items {
		e := &items[i]
		for j, binding := range e.RawDataBinding {
			switch data := binding.(type) {
			case stageFX.EffectEntityData:
				e.RawDataBinding[j] = nearEffect{data}
			case *stageFX.EffectEntityData:
				e.RawDataBinding[j] = nearEffect{*data}
			}
		}
		configureParticleLayers(e.Children)
	}
}

// PrepareStage only configures the WebAssembly release's in-memory copy.
// Stage-authored effect IDs, parameter overrides and playback stay intact.
func (g *GameHost) PrepareStage(h *engine.Host, stage *stages.Stage) {
	if runtime.GOOS != "js" || build.Debug {
		return
	}
	if v, ok := h.RenderViews.Default(); ok {
		v.SetLayerMask(v.LayerMask() | nearParticles)
		configureParticleLayers(stage.Entities)
		g.walls.collect(stage.Entities)
	}
	debug.SetGCPercent(40)
	// After loading, retire smaller batches of temporary JS handles.
	// A large collection on single-threaded WASM can block input and audio.
	h.RunAfterFrames(3, func() { debug.SetGCPercent(15) })
	// The first caption and engraved address use different font atlases.
	// Decode them before gameplay instead of blocking the first interaction.
	fonts := h.FontCache()
	for _, face := range []rendering.FontFace{rendering.FontRegular, rendering.FontItalic} {
		if fonts.HasFace(face) {
			fonts.PreloadFace(face)
		}
		fonts.PreloadFace(fonts.CSSFace(face))
	}
}
