package gameplay

import (
	"fmt"
	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
)

func (w *Watch) drop() {
	d := w.by["weight"]
	w.carry = false
	pos := w.pos.Add(w.p.Forward().Scale(.8))
	pos[1] = w.pos[1] - w.Eye + .26
	d.e.Transform.SetWorldPosition(pos)
	d.visible(true)
}
func (w *Watch) returnWeight() {
	d := w.by["weight"]
	w.flight = 0
	w.travel = 0
	w.carry = false
	d.visible(true)
	d.e.Transform.SetWorldPosition(d.home)
}
func (w *Watch) launch(shaft *Device) {
	d := w.by["weight"]
	w.carry = false
	w.flight = 1
	w.inlet = w.device(shaft.Target)
	w.travel = 0
	d.visible(true)
	d.v = matrix.Vec3{}
	d.e.Transform.SetWorldPosition(shaft.home.Add(matrix.Vec3{0, 1.4, 0}))
	Sound("valve", shaft.home)
}
func (w *Watch) ballistic(dt matrix.Float) {
	d := w.by["weight"]
	if w.carry {
		d.visible(false)
		return
	}
	d.visible(true)
	if w.cradled {
		d.e.Transform.SetWorldPosition(w.by["ballast"].home.Add(matrix.Vec3{0, .55, 0}))
		return
	}
	if w.flight == 0 {
		return
	}
	w.travel += dt
	if w.flight == 3 {
		f := min(w.travel/1.38, 1)
		mid := d.home
		mid[2] = w.returnFrom[2]
		q := matrix.Vec3Lerp(w.returnFrom, mid, min(1, f*2))
		if f > .5 {
			q = matrix.Vec3Lerp(mid, d.home, 2*f-1)
		}
		d.e.Transform.SetWorldPosition(q)
		d.rotate(f * 1080)
		if f >= 1 {
			w.returnWeight()
		}
		return
	}
	for dt > 0 {
		step := min(dt, .008)
		dt -= step
		pos := d.e.Transform.WorldPosition()
		d.v[1] -= w.Gravity * step * .5
		next := pos.Add(d.v.Scale(step))
		d.v[1] -= w.Gravity * step * .5
		if w.flight == 1 {
			hole := w.by["shaftend0"]
			if w.by["select"].step == 1 {
				hole = w.by["shaftend1"]
			}
			if w.inlet != nil {
				hole = w.inlet
			}
			if q, _, vel, ok := PortalCross(w.host, hole.e, pos, next, d.v, d.v, false); ok {
				next = q
				d.v = vel
				w.flight = 2
				Sound("cross", next)
			}
		} else {
			catch := w.device(d.Mate)
			if catch != nil && !w.bridge && next.Subtract(catch.home).Length() < catch.Radius && d.Mass*d.v.LengthSquared()*.5 >= catch.Energy {
				w.bridge = true
				w.hints = 0
				w.settle = .001
				Sound("hit", next)
				w.say("The catch lifts. Dust falls from the aqueduct.")
				w.checkpoint()
			}
			if catch != nil && next[0] > catch.home[0] {
				d.v[0] = -matrix.Abs(d.v[0]) * .09
				d.v[1] = min(-1, d.v[1])
			}
			if next[1] <= d.home[1] {
				w.flight = 3
				w.travel = 0
				w.returnFrom = next
				if !w.bridge {
					Sound("miss", next)
					w.say("Below the old strike marks. Try a longer fall.")
				}
			}
		}
		d.e.Transform.SetWorldPosition(next)
		if w.flight == 3 {
			return
		}
	}
	if w.travel > 5 {
		w.returnWeight()
		w.say("The trough returns the weight.")
	}
}
func (w *Watch) tick(dt matrix.Float) {
	b := w.by
	if w.room == 1 && w.pos[0] > 3.2 && w.pos[2] < -24 {
		w.land(2, "III   /   The Night Court")
	}
	if w.room == 2 && w.pos[2] > -21.85 {
		w.land(3, "IV   /   The Common Morning")
	}
	if w.room == 3 && w.sync {
		w.land(4, "The common main holds. A joint comes free.")
	}
	w.ballistic(dt)
	if w.bridge && w.turning < 90 {
		w.settle += dt
		if w.settle > .48 {
			if w.turning == 0 {
				Sound("bridge", b["bridge"].home)
			}
			w.turning = min(90, w.turning+dt*b["bridge"].Speed)
			if w.turning == 90 {
				w.say("Cross the aqueduct. Take the weight with you.")
			}
		}
	}
	if w.night {
		w.lift = min(3.2, w.lift+dt*b["nightgate"].Speed)
	}
	ready := true
	for _, k := range []string{"wing0", "wing1"} {
		d := b[k]
		dest := matrix.Float(d.step) * d.Speed
		d.t += min(1, dt*16) * (dest - d.t)
		if matrix.Abs(dest-d.t) > .8 {
			ready = false
		} else {
			d.t = dest
		}
		d.rotate(d.t)
	}
	alignedNow := w.lit && ready && aligned(b["lamp"].e, b["wing0"].e, b["wing1"].e, b["wall"].e, w.ShadowTolerance)
	if !w.revealed && alignedNow {
		w.say("A valve in the swallow's breast.")
		Sound("map", b["wall"].home)
	}
	w.revealed = alignedNow
	w.pulses(dt)
	w.conversation(dt)
}
func (w *Watch) land(n int, caption string) {
	w.room = n
	w.safe = w.pos
	w.hints = 0
	w.say(caption)
	w.checkpoint()
}
func (w *Watch) times() (matrix.Float, matrix.Float) {
	a, c := max(.2, w.Short), max(.2, w.Long)
	if w.shortened {
		c = max(.2, w.Bypass)
	}
	return a, c
}
func (w *Watch) pulses(dt matrix.Float) {
	a, c := w.times()
	if w.pulse > 0 {
		w.pulse += dt
		if !w.eastOnly && !w.first && w.pulse >= a {
			w.first = true
			Sound("bellA", w.by["bellA"].home)
			w.say("West bell   /   one stroke")
		}
		if (w.cradled || w.eastOnly) && !w.second && w.pulse >= c {
			w.second = true
			Sound("bellB", w.by["bellB"].home)
			w.say("East bell   /   one stroke")
		}
		if w.first && w.second && matrix.Abs(a-c) <= w.Tolerance {
			w.sync = true
			w.route()
			w.pulse = 0
			Sound("sync", w.by["prime"].home)
			w.checkpoint()
		} else if w.pulse > max(a, c)+.65 || (!w.eastOnly && !w.cradled && w.pulse > a+.72) {
			if w.eastOnly {
				w.say("East test complete. The bell drains.")
			} else if !w.cradled && !w.eastOnly {
				w.say("Only the west bell. The splitter leans.")
			} else {
				w.say(fmt.Sprintf("%.2f seconds apart. Both bells drain.", matrix.Abs(a-c)))
			}
			w.pulse = 0
		}
	}
	if w.sync {
		w.after += dt
	}
	left := w.pulse / a
	if w.eastOnly {
		left = 0
	}
	right := w.pulse / c
	if !w.cradled && !w.eastOnly {
		right = 0
	}
	Flow(3, min(1, left), min(1, right), w.shortened, w.sync)
}
func (w *Watch) animate(d *Device, dt matrix.Float) {
	b := w.by
	switch d.Role {
	case "letter", "ione":
		end := matrix.Float(0)
		if w.reading == d && w.note != "" {
			end = 1
		}
		if matrix.Abs(d.flip-end) > .0001 {
			d.flip += min(1, dt*10) * (end - d.flip)
			d.e.Transform.SetRotation(d.angle.Add(matrix.Vec3{0, 180 * d.flip, 0}))
			d.e.Transform.SetWorldPosition(d.home.Add(matrix.Vec3{0, .09 * d.flip, .24 * matrix.Cos(matrix.Deg2Rad(d.angle[1])) * d.flip}))
		}
	case "seal":
		target := w.host.EntityById(d.Target)
		if target != nil {
			p := engine.MustGetComponent[Portal](target)
			d.visible(p.Exit == "")
		}
	case "froth":
		d.visible(!w.wheel)
		d.e.Transform.SetScale(matrix.Vec3One().Scale(.73 + .11*matrix.Sin(w.time*3)))
	case "petalRing":
		f := w.device(d.Target)
		if f == nil || f.step != 2 || f.t >= f.SettleTime || w.flower {
			d.visible(false)
			break
		}
		u := f.t / max(.08, f.SettleTime)
		s := d.Radius * (.04 + u*(2-u))
		d.e.Transform.SetWorldPosition(f.e.Transform.WorldPosition().Add(d.home))
		d.e.Transform.SetScale(matrix.Vec3{s, max(.005, 1-u*u), s})
		d.visible(true)
	case "poppy":
		if w.placed {
			d.e.Transform.SetWorldPosition(b["cup"].home.Add(matrix.Vec3{0, .045, 0}))
			d.rotate(-14)
		}
	case "bridge":
		d.e.Transform.SetRotation(d.angle.Add(matrix.Vec3{0, 90 - w.turning, 0}))
	case "deck":
		d.visible(w.turning >= 89.9)
	case "catch":
		if w.bridge {
			d.rotate(55)
		}
	case "milljet":
		d.visible(w.wheel)
	case "jet":
		d.visible(!w.wheel)
	case "spill", "lamp":
		near := w.pos.Subtract(d.home).Length() < d.Reach
		// Light through the last doorway is visible from the bath as well.
		if w.door && w.by["recovery"].home.Subtract(d.home).Length() < d.Reach && w.by["home"].home.Subtract(w.pos).Length() < 16 {
			near = true
		}
		d.visible(near && (d.Role != "lamp" || w.lit))
	case "beam":
		d.visible(w.lit)
	case "valve":
		d.visible(w.revealed)
		if w.night {
			d.rotate(90)
		}
	case "nightgate":
		d.e.Transform.SetWorldPosition(d.home.Add(matrix.Vec3{0, w.lift, 0}))
	case "split":
		if w.cradled {
			d.rotate(0)
		} else {
			d.rotate(17)
		}
	case "iris0", "iris1":
		if t := w.device(d.Target); t != nil {
			d.rotate(t.t)
		}
	case "bellA", "bellB":
		a, c := w.times()
		t := w.pulse - a
		if w.eastOnly {
			t = -1
		}
		if d.Role == "bellB" {
			t = w.pulse - c
			if !w.cradled && !w.eastOnly {
				t = -1
			}
		}
		if w.sync {
			t = w.after
		}
		if t > 0 && t < 1.4 {
			d.rotate(18 * matrix.Sin(t*15) * (1 - t/1.4))
		} else {
			d.rotate(0)
		}
	case "near", "far":
		a, c := w.times()
		v := w.pulse / a
		start, end := matrix.Float(0), matrix.Float(.43)
		if d.Setting == 1 {
			start, end = .43, 1
		}
		if d.Role == "near" && w.eastOnly {
			d.visible(false)
			return
		}
		if d.Role == "far" {
			if !w.cradled && !w.eastOnly {
				d.visible(false)
				return
			}
			v = w.pulse / c
			if w.shortened {
				switch d.Setting {
				case 0:
					start, end = 0, .35
				case 5:
					start, end = .35, .55
				case 6:
					start, end = .55, 1
				default:
					d.visible(false)
					return
				}
			} else {
				splits := []matrix.Float{0, .093, .225, .503, .636, .836, .89, 1}
				start, end = splits[d.Setting], splits[d.Setting+1]
			}
		}
		d.visible(w.pulse > 0 && v >= start && v < end)
		if d.e.IsActive() {
			d.e.Transform.SetWorldPosition(matrix.Vec3Lerp(d.home, d.End, (v-start)/(end-start)))
		}
	case "vault":
		d.visible(w.sync && w.after > .24+.109*matrix.Float(d.Setting))
	}
}
