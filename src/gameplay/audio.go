package gameplay

import (
	"log/slog"

	"kaijuengine.com/engine"
	"kaijuengine.com/engine_entity_data/content_id"
	"kaijuengine.com/matrix"
	"kaijuengine.com/platform/audio"
)

// Acoustics owns the five continuously positioned sources. The two mouths
// share a recording, but have distinct playheads and attenuation radii.
//
//kaiju:component acoustics
type Acoustics struct {
	Fall        engine.EntityId  `field:"fall" tip:"Source at the broken channel"`
	Mouth       engine.EntityId  `field:"mouth" tip:"Swallow outfall"`
	Wheel       engine.EntityId  `field:"wheel" tip:"Diverted water and mechanical theme"`
	Surf        engine.EntityId  `field:"surf"`
	Insects     engine.EntityId  `field:"insects"`
	WaterLevel  matrix.Float     `field:"waterLevel" default:"0.41" clamp:"0,1"`
	IslandLevel matrix.Float     `field:"islandLevel" default:"0.33" clamp:"0,1"`
	ScoreLevel  matrix.Float     `field:"scoreLevel" default:"0.57" clamp:"0,1"`
	WalkLevel   matrix.Float     `field:"walkLevel" default:"0.30" clamp:"0,1"`
	ImpactLevel matrix.Float     `field:"impactLevel" default:"0.66" clamp:"0,1"`
	PipeLevel   matrix.Float     `field:"pipeLevel" default:"0.87" clamp:"0,1"`
	RepeatDelay matrix.Float     `field:"repeatDelay" default:"76" clamp:"22,360" tip:"Seconds between unprompted mechanical phrases"`
	WaterRange  matrix.Float     `field:"waterRange" default:"26" clamp:"4,100"`
	SignalRange matrix.Float     `field:"signalRange" default:"44" clamp:"4,120"`
	Falling     content_id.Sound `field:"falling"`
	Tide        content_id.Sound `field:"tide"`
	Cicadas     content_id.Sound `field:"cicadas"`
	Nikos       content_id.Sound `field:"nikos"`
	Ione        content_id.Sound `field:"ione"`
	Together    content_id.Sound `field:"together"`
	StepWet     content_id.Sound `field:"stepWet"`
	StepStone   content_id.Sound `field:"stepStone"`
	StepMetal   content_id.Sound `field:"stepMetal"`
	StepWood    content_id.Sound `field:"stepWood"`
	Valve       content_id.Sound `field:"valve"`
	Shutter     content_id.Sound `field:"shutter"`
	Gate        content_id.Sound `field:"gate"`
	Bridge      content_id.Sound `field:"bridge"`
	Hit         content_id.Sound `field:"hit"`
	Miss        content_id.Sound `field:"miss"`
	Pulse       content_id.Sound `field:"pulse"`
	BellA       content_id.Sound `field:"bellA"`
	BellB       content_id.Sound `field:"bellB"`
	Knock       content_id.Sound `field:"knock"`
	Reply       content_id.Sound `field:"reply"`
	Slow        content_id.Sound `field:"slow"`
	Distant     content_id.Sound `field:"distant"`
	Splash      content_id.Sound `field:"splash"`
	Cross       content_id.Sound `field:"cross"`
	Flower      content_id.Sound `field:"flower"`

	running, quiet, wheelActive, latched  bool
	master, next, air, refrain, diversion matrix.Float
	foot                                  int
	rooms                                 [5]roomTone
	voices                                []audio.VoiceHandle
	cues                                  []audioCue
	theme                                 audio.VoiceHandle
	themePos                              matrix.Vec3
	themeName                             string
	tail                                  roomTone
	tailPos                               matrix.Vec3
	owner                                 string
	host                                  *engine.Host
}

type roomTone struct {
	voice audio.VoiceHandle
	level matrix.Float
}
type audioCue struct {
	name     string
	position matrix.Vec3
}

var sanctuaryMix *Acoustics

// Mix is called by the watch controller. Listener and source movement happen
// together in LateUpdate, after all gameplay Update calls for this frame.
func Mix(volume matrix.Float, running, quiet, wheel bool) {
	a := sanctuaryMix
	if a == nil {
		return
	}
	if a.wheelActive && !wheel {
		a.latched = false
		a.next = 1
		a.stopTheme()
	}
	a.master = min(1, max(0, volume))
	a.running, a.quiet, a.wheelActive = running, quiet, wheel
}

func Sound(cue string, pos matrix.Vec3) {
	if a := sanctuaryMix; a != nil {
		a.cues = append(a.cues, audioCue{cue, pos})
	}
}

func (a *Acoustics) Start(c engine.Context) {
	sanctuaryMix = a
	a.host = c.Host
	a.owner = string(c.Entity.Id())
	a.next = 1
}

func (a *Acoustics) stopTheme() {
	if a.theme != 0 && a.host.Audio() != nil {
		a.host.Audio().Stop(a.theme)
	}
	a.theme = 0
	a.themeName = ""
}

func (a *Acoustics) Destroy(c engine.Context) {
	if sanctuaryMix == a {
		sanctuaryMix = nil
	}
	if dev := a.host.Audio(); dev != nil {
		a.stopTheme()
		if a.tail.voice != 0 {
			dev.Stop(a.tail.voice)
		}
		for _, room := range a.rooms {
			if room.voice != 0 {
				dev.Stop(room.voice)
			}
		}
		for _, v := range a.voices {
			dev.Stop(v)
		}
	}
}

func (a *Acoustics) play(id content_id.Sound, name string, at matrix.Vec3, radius, gain matrix.Float, loop bool) audio.VoiceHandle {
	if id == "" {
		return 0
	}
	dev := a.host.Audio()
	clip, err := dev.LoadSound(a.host.AssetDatabase(), string(id))
	if err != nil {
		slog.Error("Cannot play sound", "cue", name, "id", id, "error", err)
		return 0
	}
	return dev.ForSource(a.owner, name).Play3D(clip, at, 2, float32(max(3, radius)), float32(min(1, max(0, gain))), loop)
}

func (a *Acoustics) bed(i int, link engine.EntityId, id content_id.Sound, name string, radius, level, pitch, dt matrix.Float) {
	dev := a.host.Audio()
	r := &a.rooms[i]
	loc := a.host.EntityById(link)
	if loc == nil || !loc.IsActive() {
		if r.voice != 0 {
			dev.Stop(r.voice)
			r.voice = 0
		}
		return
	}
	at := loc.Transform.WorldPosition()
	r.level += (level*a.air - r.level) * min(1, dt*6)
	if r.level < .0001 {
		if r.voice != 0 {
			dev.Stop(r.voice)
			r.voice = 0
		}
		return
	}
	if !dev.IsValidVoiceHandle(r.voice) {
		r.voice = a.play(id, name, at, radius, r.level, true)
		if r.voice != 0 {
			dev.SetPitch(r.voice, float32(pitch))
		}
	} else {
		dev.Move3D(r.voice, at, 2, float32(max(3, radius)), float32(r.level))
	}
}

func (a *Acoustics) music(name string, id content_id.Sound, at matrix.Vec3) {
	if a.quiet || a.latched {
		return
	}
	dev := a.host.Audio()
	if name == a.themeName && dev.IsValidVoiceHandle(a.theme) {
		return
	}
	// A porcelain strike can interrupt a held reed. Allow the old tone
	// to ring down through a single extra voice, even on repeated map touches.
	if dev.IsValidVoiceHandle(a.theme) {
		if a.tail.voice != 0 {
			dev.Stop(a.tail.voice)
		}
		a.tail = roomTone{a.theme, a.ScoreLevel * a.refrain}
		a.tailPos = a.themePos
	}
	a.themeName = name
	a.themePos = at
	a.theme = a.play(id, name, at, a.SignalRange, a.ScoreLevel, false)
	a.next = max(22, a.RepeatDelay)
}

func (a *Acoustics) cue(q audioCue) {
	id, gain, radius, pitch := content_id.Sound(""), a.ImpactLevel, a.SignalRange, matrix.Float(1)
	switch q.name {
	case "stepStone", "stepWet", "stepMetal", "stepWood":
		switch q.name {
		case "stepStone":
			id = a.StepStone
		case "stepWet":
			id = a.StepWet
		case "stepMetal":
			id = a.StepMetal
		case "stepWood":
			id = a.StepWood
		}
		pattern := [...]matrix.Float{1.016, .94, .99, .956, 1.045, .92, 1.002, .974}
		a.foot = (a.foot + 1) % len(pattern)
		pitch = pattern[a.foot]
		gain = a.WalkLevel * pitch
		// Alternate the point of contact just under the listener.
		q.position[1] -= 1.5
		if cam := a.host.PrimaryCamera(); cam != nil {
			side := matrix.Float(.16)
			if a.foot%2 == 0 {
				side = -side
			}
			q.position = q.position.Add(cam.Forward().Cross(matrix.Vec3Up()).Scale(side))
		}
	case "valve":
		id = a.Valve
	case "shutter":
		id = a.Shutter
	case "bridge":
		id = a.Bridge
		a.music("nikos", a.Nikos, q.position)
	case "gate":
		id = a.Gate
		a.music("nikos", a.Nikos, q.position)
	case "miss":
		id = a.Miss
	case "hit":
		id = a.Hit
	case "pulse":
		id = a.Pulse
	case "bellA":
		id = a.BellA
	case "bellB":
		id = a.BellB
	case "map":
		a.music("ione", a.Ione, q.position)
		return
	case "sync":
		a.music("together", a.Together, q.position)
		a.latched = true
		return
	case "knock":
		id, gain = a.Knock, a.PipeLevel
	case "reply":
		id, gain = a.Reply, a.PipeLevel
	case "slow":
		id, gain = a.Slow, a.PipeLevel
	case "distant":
		id, gain, radius = a.Distant, a.PipeLevel*.65, a.SignalRange*2
	case "splash":
		id = a.Splash
	case "cross":
		id = a.Cross
	case "flower":
		id = a.Flower
	default:
		return
	}
	// The SDK mixer has 16 resampling lanes. Reserve five for moving
	// beds, two for the score transition and two for unrelated cues.
	// Evict before starting a voice, including accelerated simulation.
	if len(a.voices) >= 7 {
		a.host.Audio().Stop(a.voices[0])
		a.voices = append(a.voices[:0], a.voices[1:]...)
	}
	h := a.play(id, q.name, q.position, radius, gain, false)
	if h != 0 {
		if pitch != 1 {
			a.host.Audio().SetPitch(h, float32(pitch))
		}
		a.voices = append(a.voices, h)
	}
}

func (a *Acoustics) LateUpdate(c engine.Context, dt matrix.Float) {
	dev := c.Host.Audio()
	if dev == nil {
		a.cues = a.cues[:0]
		return
	}
	level := float32(a.master)
	if !a.running {
		level = 0
	}
	if dev.SoundVolume() != level {
		dev.SetSoundVolume(level)
	}
	if !a.running {
		a.cues = a.cues[:0]
		return
	}
	c.Host.FollowAudioCamera()
	live := a.voices[:0]
	for _, h := range a.voices {
		if dev.IsValidVoiceHandle(h) {
			live = append(live, h)
		}
	}
	a.voices = live
	wind, score, turn := matrix.Float(1), matrix.Float(1), matrix.Float(0)
	if a.quiet {
		wind, score = .07, 0
	}
	if a.wheelActive {
		turn = 1
	}
	a.diversion += (turn - a.diversion) * min(1, dt*6)
	a.air += (wind - a.air) * min(1, dt*2)
	a.refrain += (score - a.refrain) * min(1, dt*3)
	a.bed(0, a.Fall, a.Falling, "aqueduct", a.WaterRange*1.4, a.WaterLevel, .83, dt)
	a.bed(1, a.Mouth, a.Falling, "swallow", a.WaterRange, a.WaterLevel*(1-a.diversion), 1, dt)
	a.bed(2, a.Wheel, a.Falling, "wheel", a.WaterRange, a.WaterLevel*a.diversion, .935, dt)
	a.bed(3, a.Surf, a.Tide, "shore", 77, a.IslandLevel, .947, dt)
	a.bed(4, a.Insects, a.Cicadas, "pine", 27, a.IslandLevel*.52, 1, dt)
	for _, q := range a.cues {
		a.cue(q)
	}
	a.cues = a.cues[:0]
	a.next -= dt
	if !a.quiet && !a.latched && a.next <= 0 {
		if wheel := a.host.EntityById(a.Wheel); wheel != nil {
			a.music("nikos", a.Nikos, wheel.Transform.WorldPosition())
		}
	}
	if a.tail.voice != 0 {
		a.tail.level *= max(0, 1-dt*6)
		if a.tail.level < .001 || !dev.IsValidVoiceHandle(a.tail.voice) {
			dev.Stop(a.tail.voice)
			a.tail = roomTone{}
		} else {
			dev.Move3D(a.tail.voice, a.tailPos, 2, float32(max(3, a.SignalRange)), float32(a.tail.level))
		}
	}
	if a.theme != 0 {
		if a.refrain < .001 || !dev.IsValidVoiceHandle(a.theme) {
			a.stopTheme()
		} else {
			dev.Move3D(a.theme, a.themePos, 2, float32(max(3, a.SignalRange)), float32(a.ScoreLevel*a.refrain))
		}
	}
}
