package game_host

import (
	_ "embed"
	"game/gameplay"
	"log/slog"

	"kaijuengine.com/engine"
	"kaijuengine.com/engine/stages"
	"kaijuengine.com/platform/hid"
)

//go:embed input_actions.json
var inputActions []byte

type GameHost struct {
	walls masonry
	watch *gameplay.Watch
}

func NewGameHost(host *engine.Host) *GameHost {
	config, err := hid.ParseActionConfig(inputActions)
	if err == nil {
		host.Input, err = hid.NewActionMap(config)
	}
	if err != nil {
		slog.Error("invalid game_host/input_actions.json", "error", err)
		host.Close()
	}
	return &GameHost{}
}

func (g *GameHost) MainLoaded(host *engine.Host, mainStage stages.LoadResult) {
	g.watch = gameplay.Bind(host, mainStage)
	g.walls.attach(host, mainStage)
}
func (g *GameHost) PlaytestState() map[string]any {
	if g.watch == nil {
		return nil
	}
	return g.watch.State()
}
