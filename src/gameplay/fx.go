package gameplay

import (
	"log/slog"

	"kaijuengine.com/engine"
	"kaijuengine.com/engine/effects"
	stageMotion "kaijuengine.com/engine_entity_data/engine_entity_data_motion"
	"kaijuengine.com/matrix"
)

// Watch publishes the four instrument readings on the game thread. Each
// gauge owns its playhead and can be reassigned to another circuit in Stage.
type gaugeReading struct {
	near, far         matrix.Float
	shortcut, latched bool
	source, outlet    int
	left, right       matrix.Float
	aligned           bool
}

var gauges [4]gaugeReading
var air struct{ wheel, bridge, sync, low bool }

// Flow displays actual normalized progress through both channels, including
// independent failures and drainage. Only a solved circuit holds both marks.
func Flow(channel int, left, right matrix.Float, shortcut, latched bool) {
	if channel < 0 || channel >= len(gauges) {
		return
	}
	gauges[channel] = gaugeReading{near: min(1, max(0, left)), far: min(1, max(0, right)), shortcut: shortcut, latched: latched}
}

func Weather(wheel, bridge, sync, low bool) {
	air.wheel, air.bridge, air.sync, air.low = wheel, bridge, sync, low
}

//kaiju:component byw.tile
type FlowTile struct {
	Channel      int          `field:"Channel" clamp:"0,3" tip:"0 bath, 1 weigh house, 2 night court, 3 common morning."`
	DisplayHz    matrix.Float `field:"DisplayHz" default:"24" clamp:"8,60" tip:"Maximum update rate during a moving pulse."`
	Strike       matrix.Float `field:"Strike" default:"0.995" clamp:"0.8,1" tip:"Fraction of travel that fills a bell face."`
	Approach     matrix.Float `field:"Approach" default:"3.2" clamp:"0,12" tip:"Reader distance in metres for a fresh tracing. Zero disables."`
	SweepSeconds matrix.Float `field:"SweepSeconds" default:"1.15" clamp:"0,4" tip:"Trace duration on channels 0-2. Channel 3 always reports live."`
	tracing      matrix.Float
	nearby       bool
	last         gaugeReading
	drawn        bool
	elapsed      matrix.Float
	failed       bool
}

func (r gaugeReading) display(strike matrix.Float) map[string]any {
	flag := func(v bool) float64 {
		if v {
			return 1
		}
		return 0
	}
	if r.latched {
		r.near, r.far = 1, 1
	}
	return map[string]any{
		"Near": float64(r.near), "Far": float64(r.far) * flag(!r.shortcut), "Joint": float64(r.far) * flag(r.shortcut),
		"Shortcut": flag(r.shortcut), "East": flag(r.near >= strike), "West": flag(r.far >= strike), "Latch": flag(r.latched),
	}
}

// Reliefs reports the two collar detents, the actual drop and exit travel,
// and the two projected shutters. Nothing here decides a puzzle outcome.
func (w *Watch) Reliefs() {
	b := w.by
	spring := b["spring"]
	Flow(0, 1, 0, spring.step != spring.Setting, w.wheel)
	gauges[0].source, gauges[0].outlet = spring.step, b["receiver"].step

	// Follow the linked socket instead of assuming a fixed velocity, depth or mass.
	choice := 2
	shaft := b["shaft0"]
	if b["select"].step == shaft.Setting {
		choice = 0
	} else if b["select"].step == b["shaft1"].Setting {
		choice = 1
		shaft = b["shaft1"]
	}
	var drop, flight matrix.Float
	switch w.flight {
	case 1:
		if w.inlet != nil {
			top := shaft.home[1] + 1.4
			drop = (top - b["weight"].e.Transform.WorldPosition()[1]) / max(.01, top-w.inlet.home[1])
		}
	case 2:
		drop = 1
		weight := b["weight"]
		origin := w.linked(weight.Target, "pitch").home
		if hit := w.device(weight.Mate); hit != nil {
			axis := hit.home.Subtract(origin)
			axis[1] = 0
			flight = weight.e.Transform.WorldPosition().Subtract(origin).Dot(axis) / max(.01, axis.LengthSquared())
		}
	case 3:
		drop, flight = 1, 1
	}
	Flow(1, drop, flight, choice == 0, w.bridge)
	gauges[1].source = choice

	// Motion Y is down. Convert the physical brass notches into clockwise degrees.
	turn := func(d *Device) matrix.Float {
		angle := -d.t
		return angle - 360*matrix.Float(int(angle/360))
	}
	left, right := turn(b["wing0"]), turn(b["wing1"])
	path := func(v matrix.Float) matrix.Float {
		if !w.lit {
			return 0
		}
		if w.revealed || matrix.Abs(v) < .8 || matrix.Abs(v) > 359.2 {
			return 1
		}
		return .48
	}
	Flow(2, path(left), path(right), w.lit, w.night)
	gauges[2].left, gauges[2].right, gauges[2].aligned = left, right, w.revealed
}

func (r gaugeReading) diagram(channel int, strike matrix.Float) map[string]any {
	out := r.display(strike)
	show := func(on bool) float64 {
		if on {
			return 1
		}
		return 0
	}
	switch channel {
	case 0:
		// A matched pair moves the source to the wheel, a mismatch ends
		// the trace at the sealed inlet. The original basin is never lit too.
		out["Near"] = show(!r.shortcut && !r.latched)
		out["East"] = out["Near"]
		out["Joint"] = show(r.latched)
		if r.shortcut && !r.latched {
			out["Joint"] = float64(.28)
		}
		out["Busy"] = show(r.shortcut && !r.latched)
		out["Turn"] = show(r.latched) * 135
		for i, key := range [...]string{"Swallow", "Ram", "Bee"} {
			out["Source"+key] = show(r.source == i)
			out["Outlet"+key] = show(r.outlet == i)
		}
	case 1:
		out["Shallow"] = show(r.source == 1)
		out["Busy"] = show(r.source == 2)
		out["Drop"] = float64(r.near) * show(r.source == 0)
		out["Lower"] = float64(r.near) * show(r.source == 1)
		if r.latched {
			out["Far"], out["Joint"] = float64(0), float64(1)
			out["Drop"], out["Lower"] = float64(1), float64(0)
		}
	case 2:
		out["LeftRotation"], out["RightRotation"] = float64(r.left), float64(r.right)
		out["Aligned"] = show(r.aligned || r.latched)
	}
	return out
}

func (f *FlowTile) LateUpdate(ctx engine.Context, dt matrix.Float) {
	if f.failed || f.Channel < 0 || f.Channel >= len(gauges) {
		return
	}
	r := gauges[f.Channel]
	// Reading a tablet traces the pressure route once. Do not smooth or
	// replay the theatre's live trial as its two arrivals must be exact.
	if f.Channel != 3 && f.Approach > 0 && f.SweepSeconds > 0 {
		distance := ctx.Host.PrimaryCamera().Position().Subtract(ctx.Entity.Transform.WorldPosition()).LengthSquared()
		if distance <= f.Approach*f.Approach {
			if !f.nearby || f.last.shortcut != r.shortcut || f.last.latched != r.latched ||
				f.last.source != r.source || f.last.outlet != r.outlet {
				f.tracing = f.SweepSeconds
			}
			f.nearby = true
		} else if distance > (f.Approach+.7)*(f.Approach+.7) {
			f.nearby = false
		}
	}
	sweeping := f.tracing > 0
	f.tracing = max(0, f.tracing-dt)
	f.elapsed += dt
	if f.drawn {
		if r == f.last && !sweeping {
			return
		}
		// Never skip a change of valve, latch, terminal frame or exact arrival.
		terminal := r.source != f.last.source || r.outlet != f.last.outlet || r.aligned != f.last.aligned || r.shortcut != f.last.shortcut || r.latched != f.last.latched || (r.near == 1 && f.last.near != 1) || (r.far == 1 && f.last.far != 1) || (sweeping && f.tracing == 0)
		if !terminal && f.elapsed < 1/max(8, f.DisplayHz) {
			return
		}
	}
	p := stageMotion.PlaybackFor(ctx.Entity)
	if p == nil {
		return
	}
	p.Pause()
	p.Seek(p.Duration() * float64(1-f.tracing/max(.001, f.SweepSeconds)))
	if !f.drawn || r != f.last {
		if err := p.Set(r.diagram(f.Channel, max(.8, f.Strike))); err != nil {
			slog.Error("writing ceramic flow map", "entity", ctx.Entity.Name(), "error", err)
			f.failed = true
			return
		}
	}
	f.last, f.drawn, f.elapsed = r, true, 0
}

//kaiju:component byw.mist
type SanctuaryAir struct {
	Cue        string       `field:"Cue" default:"pollen" options:"pollen,intake,spout,basin,wheel,spray,dust,seeds" tip:"Which change of state releases this effect."`
	Delay      matrix.Float `field:"Delay" clamp:"0,30" tip:"Seconds after cue. Stagger the rows of the theatre."`
	LowDensity matrix.Float `field:"LowDensity" default:"0.48" clamp:"0.1,1" tip:"Low preset birth-rate multiplier."`
	elapsed    matrix.Float
	playing    bool
	started    bool
	density    matrix.Float
}

func (m *SanctuaryAir) requested() bool {
	switch m.Cue {
	case "spout", "basin":
		return !air.wheel
	case "wheel", "spray":
		return air.wheel
	case "dust":
		return air.bridge
	case "seeds":
		return air.sync
	default:
		return true
	}
}

func (m *SanctuaryAir) LateUpdate(ctx engine.Context, dt matrix.Float) {
	if m.requested() {
		m.elapsed += dt
	} else {
		m.elapsed = 0
	}
	play := m.requested() && m.elapsed >= m.Delay
	density := matrix.Float(1)
	if air.low {
		density = min(1, max(.1, m.LowDensity))
	}
	if m.started && m.playing == play && m.density == density {
		return
	}
	for _, v := range ctx.Entity.NamedData("Effect") {
		if b, ok := v.(*effects.Playback); ok {
			b.SetFloat("Density", density)
			if !m.started || m.playing != play {
				b.Restart()
				if !play {
					b.Stop()
				}
			}
			m.started = true
		}
	}
	m.playing, m.density = play, density
}

// Each restored knock makes a separate crest, including the quicker pair.
// Only the mesh draw sleeps between taps so it still receives the next cue.
var tapNumber uint64

func Ripple() { tapNumber++ }

//kaiju:component byw.ripples
type WaterGlass struct {
	Duration    matrix.Float `field:"Duration" default:"0.39" clamp:"0.1,2" tip:"Seconds from the tap to the rim."`
	StartRadius matrix.Float `field:"StartRadius" default:"0.12" clamp:"0.02,0.8" tip:"Fraction of the authored ripple radius just after a tap."`
	rest        matrix.Vec3
	observed    uint64
	age         matrix.Float
	showing     bool
}

func (g *WaterGlass) Start(ctx engine.Context) {
	g.rest = ctx.Entity.Transform.Scale()
	g.observed = tapNumber
	if draw := ctx.Entity.ShaderData(); draw != nil {
		draw.Deactivate()
	}
}

func (g *WaterGlass) LateUpdate(ctx engine.Context, dt matrix.Float) {
	if tapNumber != g.observed {
		g.age = 0
		g.observed = tapNumber
		g.showing = true
		if draw := ctx.Entity.ShaderData(); draw != nil {
			draw.Activate()
		}
	}
	if !g.showing {
		return
	}
	t := g.age / max(.1, g.Duration)
	if t >= 1 {
		g.showing = false
		if draw := ctx.Entity.ShaderData(); draw != nil {
			draw.Deactivate()
		}
		ctx.Entity.Transform.SetScale(g.rest)
		return
	}
	// Radial expansion while the meniscus remains at its authored height.
	radius := 1 - (1-g.StartRadius)*(1-t)*(1-t)
	ctx.Entity.Transform.SetScale(matrix.Vec3{g.rest[0] * radius, g.rest[1], g.rest[2] * radius})
	g.age += dt
}
