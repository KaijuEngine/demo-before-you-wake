package gameplay

import (
	"fmt"
	"kaijuengine.com/engine"
	"kaijuengine.com/engine/stages"
	"kaijuengine.com/matrix"
)

//kaiju:component byw.path
type Footing struct {
	Width   matrix.Float `field:"Width" default:"5"`
	Depth   matrix.Float `field:"Depth" default:"5"`
	Barrier bool         `field:"Barrier"`
	e       *engine.Entity
}

//kaiju:component byw.device
type Device struct {
	Energy       matrix.Float `field:"Energy" default:"510" clamp:"0,50000" tip:"Minimum energy at impact, in joules."`
	flip         matrix.Float
	End          matrix.Vec3     `field:"End"`
	Radius       matrix.Float    `field:"Radius" default:"0.63"`
	Channel      int             `field:"Channel" default:"2" clamp:"0,2" tip:"Required animal, Swallow 0, Ram 1, Bee 2."`
	Role         string          `field:"Role"`
	Target       engine.EntityId `field:"Target"`
	Mate         engine.EntityId `field:"Mate"`
	Speed        matrix.Float    `field:"Speed" default:"1" animate:"true"`
	Setting      int             `field:"Setting" tip:"Starting detent. Swallow 0, Ram 1, Bee 2. On streams and windows this is the sequence number."`
	Text         string          `field:"Text"`
	Reach        matrix.Float    `field:"Reach" default:"2.7"`
	DistantScale matrix.Float    `field:"DistantScale" default:"1" clamp:"1,3" tip:"Poppy silhouette multiplier on the distant side of the joint. Use 1 for true scale."`
	InletPose    matrix.Vec3     `field:"InletPose" tip:"Additional tilt while the flower is in the distant waterfall."`
	restScale    matrix.Vec3
	FloatPose    matrix.Vec3  `field:"FloatPose" tip:"Pitch, yaw and roll of the flower resting on the surface."`
	SettleTime   matrix.Float `field:"SettleTime" default:"0.64" clamp:"0.08,4" tip:"Seconds from contact to rest."`
	Mass         matrix.Float `field:"Mass" default:"12" clamp:"0.1,100" tip:"Kilograms of ballast."`
	e            *engine.Entity
	home, angle  matrix.Vec3
	v            matrix.Vec3
	step         int
	t            matrix.Float
}

//kaiju:component byw.watch
type Watch struct {
	garden          horticulture
	ShadowTolerance matrix.Float `field:"ShadowTolerance" default:"0.18"`
	AnswerDelay     matrix.Float `field:"AnswerDelay" default:"3.8"`
	journey
	prompt                             string
	Eye                                matrix.Float `field:"Eye" default:"1.6"`
	Gravity                            matrix.Float `field:"Gravity" default:"9.81"`
	Tolerance                          matrix.Float `field:"Tolerance" default:"0.26" clamp:"0.01,3" tip:"Maximum difference in arrival times in seconds."`
	Short                              matrix.Float `field:"Short" default:"2.8"`
	Long                               matrix.Float `field:"Long" default:"5.2"`
	Bypass                             matrix.Float `field:"Bypass" default:"2.88"`
	p                                  *Player
	host                               *engine.Host
	devices                            []*Device
	by                                 map[string]*Device
	paths                              []*Footing
	pos, spawn, safe                   matrix.Vec3
	wheel, flower, bridge, night, sync bool
	time, walk, hold, show             matrix.Float
	note, caption                      string
	room, hints                        int
}

func Bind(host *engine.Host, loaded stages.LoadResult) *Watch {
	type links struct{ Watch, Acoustics *engine.Entity }
	l, err := stages.Bind[links](loaded)
	if err != nil {
		panic(err)
	}
	w := engine.MustGetComponent[Watch](l.Watch)
	w.host = host
	w.p = engine.MustGetComponent[Player](l.Watch)
	w.pos = l.Watch.Transform.WorldPosition()
	w.spawn = w.pos
	w.safe = w.pos
	w.by = map[string]*Device{}
	for _, e := range loaded.Entities {
		w.garden.link(e)
		if d, ok := engine.GetComponent[Device](e); ok {
			d.e = e
			d.home = e.Transform.WorldPosition()
			d.angle = e.Transform.Rotation()
			d.restScale = e.Transform.Scale()
			d.step = d.Setting
			switch d.Role {
			case "spring", "receiver", "select", "branch", "return", "beamDial", "door":
				d.step = ((d.step % 3) + 3) % 3
			}
			d.t = matrix.Float(d.step) * 120
			w.by[d.Role] = d
			w.devices = append(w.devices, d)
		}
		if f, ok := engine.GetComponent[Footing](e); ok {
			f.e = e
			w.paths = append(w.paths, f)
		}
	}
	w.initialise()
	w.garden.survey(w, 0)
	// The waterworks are visible behind the title before the first input frame.
	for _, d := range w.devices {
		w.animate(d, 0)
	}
	return w
}
func (w *Watch) State() map[string]any {
	return map[string]any{"winding": w.carry, "cradled": w.cradled, "answered": w.answered, "lit": w.lit, "revealed": w.revealed, "ione": w.ione, "door": w.door, "placed": w.placed, "pulse": w.pulse, "mode": w.p.mode, "quality": w.p.Quality, "note": w.note, "prompt": w.prompt, "eye": w.pos, "room": w.room, "wheel": w.wheel, "bridge": w.bridge, "night": w.night, "sync": w.sync, "flower": w.flower, "look": w.p.Forward(), "time": w.time, "caption": w.caption}
}
func (w *Watch) say(s string) { w.caption = s; w.show = 4 }
func (d *Device) visible(on bool) {
	if on != d.e.IsActive() {
		if on {
			d.e.Activate()
		} else {
			d.e.Deactivate()
		}
	}
}
func (d *Device) rotate(a matrix.Float) {
	v := d.angle.Add(matrix.Vec3{0, 0, a})
	if d.e.Transform.Rotation() != v {
		d.e.Transform.SetRotation(v)
	}
}
func (d *Device) pair(other *Device) {
	p := engine.MustGetComponent[Portal](d.e)
	if other == nil {
		p.Exit = ""
	} else {
		p.Exit = other.e.Id()
	}
}
func (w *Watch) floor(p matrix.Vec3) (matrix.Vec3, bool) {
	ok := false
	best := matrix.Float(-1000)
	for _, f := range w.paths {
		if !f.e.IsActive() {
			continue
		}
		at := f.e.Transform.WorldPosition()
		x, z := matrix.Abs(at[0]-p[0])-f.Width/2, matrix.Abs(at[2]-p[2])-f.Depth/2
		dy := at[1] + w.Eye - p[1]
		if f.Barrier {
			if x < .22 && z < .22 && matrix.Abs(dy) < 2 {
				return p, false
			}
			continue
		}
		if x <= .001 && z <= .001 && dy < .34 && dy > -.46 {
			best = max(best, at[1]+w.Eye)
			ok = true
		}
	}
	p[1] = best
	return p, ok
}
func (w *Watch) move(dt matrix.Float) {
	prev := w.pos
	v := w.p.Step()
	for _, axis := range []int{0, 2} {
		p := w.pos
		p[axis] += v[axis]
		if w.blocked(p) {
			continue
		}
		if g := w.by["gate"]; g.t < 2.1 && matrix.Abs(p[0]-g.home[0]) < 1.55 && matrix.Abs(p[2]-g.home[2]) < .46 {
			continue
		}
		if q, ok := w.floor(p); ok {
			w.pos = q
		}
	}
	for _, d := range w.devices {
		if p, ok := engine.GetComponent[Portal](d.e); !ok || !p.Walkable {
			continue
		}
		if out, look, _, cross := PortalCross(w.host, d.e, prev, w.pos, w.p.Forward(), v, true); cross {
			w.pos = out
			w.p.Look(look)
			Sound("cross", out)
			w.safe = out.Add(look.Scale(.55))
			w.safe[1] = out[1]
			if d.Role == "arch" {
				w.room = 1
			} else if d.Role == "upper" {
				w.room = 0
			}
			w.arrive(d)
			w.hints = 0
			return
		}
	}
	w.walk += prev.Subtract(w.pos).Length()
	if w.walk > .98 {
		w.walk = 0
		cue := "stepStone"
		if w.pos[2] > 7.5 {
			cue = "stepWet"
		}
		Sound(cue, w.pos)
	}
}
func (w *Watch) poppy(d *Device, dt matrix.Float) {
	if w.flower {
		d.visible(w.placed)
		return
	}
	if d.step == 2 {
		if d.t >= d.SettleTime {
			return
		}
		d.t = min(d.t+dt, d.SettleTime)
		t := d.t / max(d.SettleTime, .08)
		t = 1 - (1-t)*(1-t)*(1-t)
		d.e.Transform.SetRotation(matrix.Vec3Lerp(d.v, d.angle.Add(d.FloatPose), t))
		return
	}
	// Protect the outline of the petals against sky haze at the far inlet.
	// The swept point and its velocity stay in world units on both sides.
	if d.step == 0 {
		s := d.restScale.Scale(max(1, d.DistantScale))
		if d.e.Transform.Scale() != s {
			d.e.Transform.SetScale(s)
		}
		if w.time < 1.15 && d.e.Transform.Rotation() != d.angle.Add(d.InletPose) {
			d.e.Transform.SetRotation(d.angle.Add(d.InletPose))
		}
	}
	if w.time < 1.15 {
		return
	}
	p := d.e.Transform.WorldPosition()
	d.v[1] -= .5 * w.Gravity * dt
	q := p.Add(d.v.Scale(dt))
	d.v[1] -= .5 * w.Gravity * dt
	if d.step == 0 {
		if at, _, v, ok := PortalCross(w.host, w.host.EntityById(d.Target), p, q, d.v, d.v, false); ok {
			q = at
			d.e.Transform.SetScale(d.restScale)
			d.v = v.Normal().Scale(d.Speed)
			d.step = 1
			Sound("splash", q)
		}
	} else if q[1] < .105 {
		q[1] = .079
		d.step = 2
		d.t = 0
		d.v = d.e.Transform.Rotation()
		w.say("A poppy settles in the shallows.")
	}
	d.e.Transform.SetWorldPosition(q)
	if d.step != 2 {
		roll := 20 + 24*matrix.Sin(w.time*4)
		pitch := 26 * matrix.Cos(w.time*3.2)
		if d.step == 1 {
			pitch -= 42
		}
		pose := d.angle
		if d.step == 0 {
			pose = pose.Add(d.InletPose)
		}
		d.e.Transform.SetRotation(pose.Add(matrix.Vec3{pitch, 0, roll}))
	}
}

const pickPrompt = "F    Pick the poppy"

var symbols = []string{"Swallow", "Ram", "Bee"}

func (w *Watch) operate(d *Device) string {
	switch d.Role {
	case "poppy":
		if !w.flower && d.step == 2 {
			return pickPrompt
		}
	case "letter":
		return "E    Turn the tile"
	case "spring", "receiver":
		if !w.wheel {
			name := "Spring"
			if d.Role == "receiver" {
				name = "Wheel"
			}
			return fmt.Sprintf("E / Q    %s   /   %s", name, symbols[d.step])
		}
	}
	return w.label(d)
}
func (w *Watch) turn(d *Device, rev bool) {
	switch d.Role {
	case "poppy":
		w.flower = true
		w.checkpoint()
		w.say("Kept for Ione.")
		Sound("flower", w.pos)
	case "letter":
		w.reading = d
		w.note = d.Text
		Sound("map", d.home)
	case "spring", "receiver":
		if w.by["poppy"].step < 1 && !w.flower {
			w.say("Wait for the flower to clear the joint.")
			return
		}
		d.step = (d.step + 1) % 3
		if rev {
			d.step = (d.step + 1) % 3
		}
		Sound("valve", d.home)
		a, b := w.by["spring"], w.by["receiver"]
		if a.step == w.by["spring"].Setting {
			w.say("Swallow in use   /   ornamental pool")
		}
		if a.step == b.step && a.step != a.Setting {
			w.wheel = true
			w.checkpoint()
			w.configure()
			w.say("The grille lifts. Walk through the arch.")
			Sound("gate", w.by["gate"].home)
		} else if a.step != 0 {
			w.say("No matching outlet   /   turn the wheel collar")
		}
	default:
		w.use(d, rev)
	}
}
func (w *Watch) Update(ctx engine.Context, dt matrix.Float) {
	if w.p == nil {
		return
	}
	defer w.publish()
	w.host = ctx.Host
	p := w.p
	active := p.Tick(ctx.Host, float64(dt))
	Mix(p.Volume, active, w.quiet, w.wheel)
	if p.TakeReplay() {
		w.restart()
	}
	if !active {
		return
	}
	dt = min(dt, .08)
	w.time += dt
	if w.show -= dt; w.show <= 0 {
		w.caption = ""
	}
	in := ctx.Host.Input
	if in.Pressed("reset") {
		w.reset()
	}
	if in.Pressed("hint") {
		w.hint()
	}
	w.move(dt)
	w.tick(dt)
	w.garden.survey(w, dt)
	p.Pose(w.pos)
	var target *Device
	best := matrix.Float(-100)
	for _, d := range w.devices {
		w.animate(d, dt)
		switch d.Role {
		case "spring", "receiver", "select", "branch", "return", "beamDial", "door":
			d.t += (matrix.Float(d.step*120) - d.t) * min(1, dt*12)
			d.rotate(d.t)
		case "poppy":
			w.poppy(d, dt)
		case "wheel":
			if w.wheel {
				d.t += dt * d.Speed
				d.rotate(d.t)
			}
		case "gate":
			if w.wheel {
				d.t = min(d.t+dt*d.Speed, 3.18)
				d.e.Transform.SetWorldPosition(d.home.Add(matrix.Vec3{0, d.t, 0}))
			}
		}
		if w.operate(d) == "" || !d.e.IsActive() {
			continue
		}
		delta := d.e.Transform.WorldPosition().Subtract(w.pos)
		dist := delta.Length()
		if dist > d.Reach {
			continue
		}
		dot := delta.Normal().Dot(p.Forward())
		score := dot - dist*.065
		if d.Role == "weight" && w.carry {
			continue
		}
		if in.Pressed("carry") && (d.Role == "shaft0" || d.Role == "shaft1" || d.Role == "ballast") {
			score += 1
		}
		if (dot > .70 || dist < 1.56) && score > best {
			target = d
			best = score
		}
	}
	prompt := ""
	use := in.Pressed("interact") || in.Pressed("rotate") || in.Pressed("carry")
	if target == nil && w.carry && w.note == "" {
		prompt = "F    Put down the weight"
		if in.Pressed("carry") {
			w.drop()
		}
	}
	if w.note == "" {
		w.reading = nil
	}
	if w.note != "" {
		prompt = "E    Close"
		if use {
			w.note = ""
		}
	} else if target != nil {
		prompt = w.operate(target)
		if use {
			w.turn(target, in.Pressed("rotate"))
		}
	}
	Weather(w.wheel, w.bridge, w.sync, p.renderQuality() == 0)
	w.Reliefs()
	w.prompt = prompt
	p.HUD(prompt, w.caption, w.note)
}
