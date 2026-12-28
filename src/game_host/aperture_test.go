package game_host

import (
	"testing"

	"kaijuengine.com/engine/stages"
	stageFX "kaijuengine.com/engine_entity_data/engine_entity_data_effect"
	"kaijuengine.com/rendering"
)

func TestApertureLayersRetainAuthoring(t *testing.T) {
	source := stageFX.EffectEntityData{Id: "spray", Parameters: `{"Density":0.67}`}
	untouched := struct{ Value int }{24}
	room := []stages.EntityDescription{{RawDataBinding: []any{untouched, &source}, Children: []stages.EntityDescription{{RawDataBinding: []any{source}}}}}
	configureParticleLayers(room)
	configureParticleLayers(room)
	if nearParticles&rendering.RenderLayerAll != 0 || nearParticles == 0 {
		t.Fatal("particle layer must be distinct from ordinary camera layers")
	}
	if room[0].RawDataBinding[0] != untouched {
		t.Fatal("unrelated component changed")
	}
	for _, result := range []any{room[0].RawDataBinding[1], room[0].Children[0].RawDataBinding[0]} {
		effect, ok := result.(nearEffect)
		if !ok || effect.EffectEntityData != source {
			t.Fatalf("effect changed: %#v", result)
		}
	}
}
