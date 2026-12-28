package gameplay

import (
	"encoding/json"

	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
)

type journey struct {
	eastOnly                                                                     bool
	reading, inlet                                                               *Device
	archiveAt                                                                    matrix.Vec3
	carry, cradled, lit, revealed, ione, door, quiet, placed, answered, returned bool
	flight, knocks                                                               int
	pulse, travel, turning, lift, settle, echo, archive, after, closing          matrix.Float
	first, second, shortened                                                     bool
	returnFrom                                                                   matrix.Vec3
}
type record struct {
	Carry                                                                     bool
	Version                                                                   int
	Room                                                                      int
	At                                                                        matrix.Vec3
	Wheel, Flower, Bridge, Night, Sync, Ione, Door, Placed, Answered, Cradled bool
}

func (w *Watch) checkpoint() {
	if w.p == nil {
		return
	}
	b, _ := json.Marshal(record{w.carry, 1, w.room, w.safe, w.wheel, w.flower, w.bridge, w.night, w.sync, w.ione, w.door, w.placed, w.answered, w.cradled})
	saveWatch(b)
}
func (w *Watch) initialise() {
	var r record
	if json.Unmarshal(readWatch(), &r) == nil && r.Version == 1 && r.Room >= 0 && r.Room <= 5 {
		w.pos = r.At
		w.safe = r.At
		w.room = r.Room
		w.wheel = r.Wheel
		w.flower = r.Flower
		w.bridge = r.Bridge
		w.night = r.Night
		w.sync = r.Sync
		w.door = r.Door
		w.placed = r.Placed
		w.answered = r.Answered
		w.cradled = r.Cradled
		w.carry = r.Carry
		w.ione = r.Ione
		w.quiet = w.room == 5
		if w.wheel {
			w.by["gate"].t = 3.18
			w.by["spring"].step = 1
			w.by["receiver"].step = 1
			stem := w.by["poppy"]
			stem.step, stem.t = 2, stem.SettleTime
			stem.e.Transform.SetRotation(stem.angle.Add(stem.FloatPose))
			stem.e.Transform.SetWorldPosition(matrix.Vec3{.3, .079, 8.35})
		}
		if w.bridge {
			w.turning = 90
		}
		if w.night {
			w.lit = true
			w.lift = 3.2
			w.by["beamDial"].step = w.by["beamDial"].Channel
			w.by["wing0"].step = 0
			w.by["wing1"].step = 0
		}
		if w.sync {
			w.after = 15
		}
		if w.door {
			w.by["door"].step = w.by["door"].Channel
		}
	}
	w.configure()
}
func (w *Watch) configure() {
	d := w.by
	source := w.linked(d["spring"].Target, "fall")
	dest := w.linked(d["poppy"].Mate, "mouth")
	other := w.linked(d["receiver"].Target, "mill")
	if w.wheel {
		dest, other = other, dest
	}
	source.pair(dest)
	dest.pair(source)
	other.pair(nil)
	for _, k := range []string{"wing0", "wing1"} {
		d[k].t = matrix.Float(d[k].step) * d[k].Speed
		d[k].rotate(d[k].t)
	}
	w.route()
}
func (w *Watch) restart() {
	w.journey = journey{}
	w.wheel = false
	w.bridge = false
	w.flower = false
	w.night = false
	w.sync = false
	w.time = 0
	w.room = 0
	w.hints = 0
	w.pos = w.spawn
	w.safe = w.spawn
	w.note = ""
	w.caption = ""
	for _, d := range w.devices {
		d.e.Transform.SetWorldPosition(d.home)
		d.rotate(0)
		d.step = d.Setting
		d.flip = 0
		d.t = matrix.Float(d.step * 120)
		d.v = matrix.Vec3Zero()
		d.visible(true)
	}
	w.configure()
}
func (w *Watch) arrive(d *Device) {
	switch d.Role {
	case "home":
		w.room = 5
		w.quiet = true
		w.say("Recovery   /   Ione")
	case "recovery":
		w.room = 4
		w.quiet = false
		if w.answered {
			w.returned = true
			w.quiet = true
		}
	case "arch":
		w.say("II    /    The Weigh House")
	case "upper":
		w.say("I    /    Bath of Swallows")
	}
	w.checkpoint()
}
func (w *Watch) blocked(p matrix.Vec3) bool {
	x, z := p[0], p[2]
	if x > 2.5 && x < 17.5 && z < -21.95 && z > -23.06 && (w.lift < 2.25 || matrix.Abs(x-10) > 2.02) {
		return true
	}
	if x > 2.58 && x < 17.5 && z < -36.18 {
		return true
	}
	if matrix.Abs(x+4.65) < 1.5 && z > -1.47 && z < -.57 && !w.door {
		return true
	}
	if w.room == 5 && z > 1.1 && w.placed && !w.answered {
		w.say("The cup. The old heating pipe.")
		return true
	}

	if z < -7.5 && z > -12.51 && x > -12.5 && x < -7.5 && w.turning < 88 && z < -12.09 {
		return true
	}
	if x > 7.5 && z > -7.5 && z < -2.5 && !w.night {
		return true
	}
	return false
}
func (w *Watch) reset() {
	w.pos = w.safe
	w.reading = nil
	w.note = ""
	w.caption = ""
	w.hints = 0
	w.p.Look(matrix.Vec3{0, 0, -1})
	if w.room == 3 {
		w.p.Look(matrix.Vec3{0, 0, 1})
	}
	if !w.bridge {
		w.returnWeight()
	}
	if !w.night {
		w.lit = false
	}
	if !w.sync {
		w.pulse = 0
		w.first = false
		w.second = false
		w.cradled = false
		if w.bridge {
			w.carry = true
		}
	}
	for _, d := range w.devices {
		switch d.Role {
		case "spring", "receiver":
			if w.wheel {
				continue
			}
		case "wing0", "wing1", "beamDial":
			if w.night {
				continue
			}
		case "door":
			if w.door {
				continue
			}
		case "branch", "return", "select":
		default:
			continue
		}
		d.step = d.Setting
	}
	w.route()
	w.say("Landing restored. Completed repairs hold.")
}
func (w *Watch) hint() {
	hints := [][3]string{
		{"Trace the falling water to the ceramic map.", "Swallow feeds the pool. Choose a free pair.", "Set both collars to Ram. Walk through the raised grille."},
		{"A longer fall means a faster exit.", "Match the dial to the deeper, western shaft. The weight comes back.", "Take the sphere with F. Set Swallow with Q. Drop it at the left shaft."},
		{"Find the warm lamp by the stairs. Trace Ione's two wings.", "Set Bee. Turn the wheels until both halves point upright.", "From reset use Q on the lamp, Q twice on the left wheel and E three times on the right. Turn the valve behind the wings."},
		{"Prime the bells and watch the two marks on the glaze.", "Set the weight in the right cradle. The east course is longer.", "Press F at the cradle. Set both collars to Bee. Prime again."},
		{"The bells can keep time on their own.", "The freed joint is under the olive, back in the first court.", "Turn the home collar to Bee. Take the poppy by the bath and walk through."},
		{"Someone left a cup in the light.", "Put the poppy in the chipped cup.", "Tap twice on the pipe. Wait, then return through the doorway."}}
	n := 0
	if w.wheel {
		n = 1
	}
	if w.bridge {
		n = 2
	}
	if w.night {
		n = 3
	}
	if w.sync {
		n = 4
	}
	if w.room == 5 {
		n = 5
	}
	w.note = hints[n][min(2, w.hints)]
	w.hints++
}
func (w *Watch) device(id engine.EntityId) *Device {
	e := w.host.EntityById(id)
	if e == nil {
		return nil
	}
	d, _ := engine.GetComponent[Device](e)
	return d
}

// An inspector target overrides the role fallback. Only a socket can take part.
func (w *Watch) linked(id engine.EntityId, key string) *Device {
	if id != "" && w.host != nil {
		if d := w.device(id); d != nil {
			if _, ok := engine.GetComponent[Portal](d.e); ok {
				return d
			}
		}
	}
	return w.by[key]
}
func (w *Watch) route() {
	b := w.by
	connect := func(a, c *Device, open bool) {
		if a == nil || c == nil {
			return
		}
		if open {
			a.pair(c)
			c.pair(a)
		} else {
			a.pair(nil)
			c.pair(nil)
		}
	}
	pitch := w.linked(b["weight"].Target, "pitch")
	pitch.pair(nil)
	for _, suffix := range []string{"0", "1"} {
		shaft := b["shaft"+suffix]
		inlet := w.linked(shaft.Target, "shaftend"+suffix)
		inlet.pair(nil)
		if b["select"].step == shaft.Setting {
			connect(inlet, pitch, true)
		}
	}
	circuit := func(key, left, right string, on bool) {
		d := b[key]
		connect(w.linked(d.Target, left), w.linked(d.Mate, right), on)
	}
	circuit("beamDial", "lens", "projector", w.lit)
	w.shortened = b["branch"].step == b["return"].step && b["branch"].step != 0
	circuit("branch", "inlet", "outlet", w.shortened && !w.sync)
	circuit("door", "home", "recovery", w.door)
}
func (w *Watch) label(d *Device) string {
	switch d.Role {
	case "weight":
		if !w.carry && w.flight == 0 && !w.sync && !w.cradled {
			return "F    Lift the counterweight"
		}
	case "shaft0", "shaft1":
		if !w.bridge {
			return "F    Lower weight   /   " + symbols[d.Setting]
		}
	case "select":
		if !w.bridge {
			return "Q / E    Inclined spout   /   " + symbols[d.step]
		}
	case "archive":
		return "E    Play shift change"
	case "beamDial":
		if !w.night {
			return "Q / E    Inspection lamp   /   " + symbols[d.step]
		}
	case "iris0", "iris1":
		if !w.night {
			return "Q / E    Turn the pierced shutter"
		}
	case "valve":
		if !w.night && w.revealed {
			return "E    Turn the hidden valve"
		}
	case "ione":
		return "E    Turn the last piece"
	case "prime":
		if !w.sync {
			return "E    Prime the main        Q    Test east bell"
		}
	case "ballast":
		if !w.sync {
			if !w.cradled && !w.carry {
				return "F    Recall the weight"
			}
			if w.cradled {
				return "F    Lift the weight"
			}
			return "F    Return weight to cradle"
		}
	case "branch", "return":
		if !w.sync {
			return "Q / E    Pressure main   /   " + symbols[d.step]
		}
	case "door":
		if !w.door {
			return "Q / E    Recovery   /   " + symbols[d.step]
		}
	case "cup":
		if !w.placed {
			return "E    Leave her the flower"
		}
	case "knock":
		if !w.answered && w.knocks < 2 {
			return "E    Tap the heating pipe"
		}
	}
	return ""
}
func (w *Watch) use(d *Device, rev bool) {
	b := w.by
	delta := 1
	if rev {
		delta = -1
	}
	switch d.Role {
	case "archive":
		w.archiveAt = d.home
		w.archive = .001
	case "weight":
		w.carry = true
		Sound("hit", d.home)
		w.say("F   /   carry or lower onto a socket")
	case "shaft0", "shaft1":
		if !w.carry {
			w.say("Empty hands. The bronze weight rests in its cradle.")
			return
		}
		if b["select"].step != d.Setting {
			w.say("Blocked. The inclined spout bears a different animal.")
			return
		}
		w.launch(d)
	case "select", "branch", "return", "door", "beamDial":
		if w.flight != 0 || w.pulse > 0 {
			w.say("Under pressure. Wait for the channel to drain.")
			return
		}
		if d.Role == "door" && !w.sync {
			w.say("Busy   /   shared by two pressure bells")
			return
		}
		d.step = (d.step + 3 + delta) % 3
		Sound("valve", d.home)
		switch d.Role {
		case "door":
			w.door = d.step == d.Channel
			if w.door {
				w.say("Recovery   /   connected")
				w.checkpoint()
			} else {
				w.say("Ione's lintel bears a bee.")
			}
		case "beamDial":
			w.lit = d.step == d.Channel
			if !w.lit {
				w.say("No inspection light. Look for the bee.")
			}
		case "select":
			if d.step == 2 {
				w.say("Bee is in use at the inspection lamp.")
			}
		}
		w.route()
	case "iris0", "iris1":
		if !w.lit {
			w.say("No beam. Check the collar at the foot of the stairs.")
			return
		}
		s := w.device(d.Target)
		s.step += delta
		Sound("shutter", d.home)
	case "valve":
		if !w.ione {
			w.say("A loose address tile waits under the inspection lamp.")
			return
		}
		w.night = true
		w.hints = 0
		w.checkpoint()
		Sound("gate", d.home)
		w.say("The southern grille rises.")
	case "ione":
		w.ione = true
		w.reading = d
		w.note = d.Text
		Sound("map", d.home)
		w.checkpoint()
	case "prime":
		if w.pulse > 0 {
			w.say("The bells are still draining.")
			return
		}
		w.first = false
		w.second = false
		w.eastOnly = rev
		w.pulse = .001
		Sound("pulse", d.home)
	case "ballast":
		if w.pulse > 0 {
			return
		}
		if !w.cradled && !w.carry {
			w.carry = true
			w.say("The return line delivers the weight. Lower it into the cradle.")
			Sound("cross", d.home)
			return
		}
		w.carry = w.cradled
		w.cradled = !w.cradled
		Sound("hit", d.home)
		w.checkpoint()
		if w.cradled {
			w.say("The splitter rests level.")
		}
	case "cup":
		if !w.flower {
			w.say("The poppy is still at the bath.")
			return
		}
		w.placed = true
		Sound("flower", d.home)
		w.checkpoint()
	case "knock":
		if !w.placed {
			w.say("I owe her a flower.")
			return
		}
		if w.knocks < 2 {
			w.knocks++
			w.tap("knock", "A tap on the pipe.", d.home)
			if w.knocks == 2 {
				w.echo = .001
			}
		}
	}
}
func (w *Watch) tap(c, s string, at matrix.Vec3) { Sound(c, at); Ripple(); w.say(s) }
func (w *Watch) conversation(dt matrix.Float) {
	at := w.by["knock"].home
	if w.archive > 0 {
		t := w.archive
		w.archive += dt
		for i, a := range []matrix.Float{.15, .64, 1.8, 2.08, 2.96} {
			if t < a && w.archive >= a {
				w.tap([]string{"knock", "knock", "reply", "reply", "slow"}[i], []string{"Nikos    |", "Nikos    |   |", "Ione    |", "Ione    | |", "Ione    | |      —"}[i], w.archiveAt)
			}
		}
		if w.archive > 4 {
			w.archive = 0
		}
	}
	if w.echo > 0 {
		t := w.echo
		w.echo += dt
		for i, a := range []matrix.Float{0, .27, 1.12, 4.52} {
			v := a + w.AnswerDelay
			if t < v && w.echo >= v {
				if i == 3 {
					at = w.by["archive"].home
				}
				w.tap([]string{"reply", "reply", "slow", "distant"}[i], []string{"Behind the glass    |", "Behind the glass    | |", "Behind the glass    | |      —", "Across the fault    |  |   | |     —"}[i], at)
				if i == 3 {
					w.answered = true
					w.checkpoint()
				}
			}
		}
		if w.echo > w.AnswerDelay+7 {
			w.echo = 0
			w.say("Sunlight through the joint.")
		}
	}
	if w.returned {
		w.closing += dt
		if w.closing > 10 {
			w.p.Credits()
			w.returned = false
		}
	}
}
