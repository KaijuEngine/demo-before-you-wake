package gameplay

import (
	"encoding/json"
	"log/slog"

	"kaijuengine.com/build"
	"kaijuengine.com/matrix"
)

func saveWatch(data []byte) {
	if !build.Ai_driver {
		if err := writePlayerData("watch", data); err != nil {
			slog.Warn("Could not store this watch", "error", err)
		}
	}
}
func readWatch() []byte {
	if build.Ai_driver {
		return nil
	}
	return readPlayerData("watch")
}

type playerPreferences struct {
	Sensitivity, FOV, Volume            matrix.Float
	Quality                             int
	ReducedMotion, Captions, RealTimeGI bool
}

func (p *Player) savePreferences() {
	if build.Ai_driver {
		return
	}
	b, err := json.Marshal(playerPreferences{
		Sensitivity: p.Sensitivity, FOV: p.FOV, Volume: p.Volume, Quality: p.Quality,
		ReducedMotion: p.ReducedMotion, Captions: p.Captions, RealTimeGI: p.RealTimeGI,
	})
	if err == nil {
		err = writePlayerData("preferences", b)
	}
	if err != nil {
		slog.Warn("Could not store preferences", "error", err)
	}
}

func (p *Player) loadPreferences() {
	if build.Ai_driver {
		return
	}
	var v playerPreferences
	if json.Unmarshal(readPlayerData("preferences"), &v) != nil {
		return
	}
	if v.Sensitivity < .1 || v.Sensitivity > 4 || v.FOV < 48 || v.FOV > 95 || v.Volume < 0 || v.Volume > 1 || v.Quality < 0 || v.Quality > 2 {
		return
	}
	p.FOV, p.Sensitivity, p.Volume = v.FOV, v.Sensitivity, v.Volume
	p.RealTimeGI = v.RealTimeGI
	p.Quality, p.ReducedMotion, p.Captions = v.Quality, v.ReducedMotion, v.Captions
}
