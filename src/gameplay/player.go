package gameplay

import (
	"log/slog"
	"runtime"
	"strings"

	"kaijuengine.com/build"
	"kaijuengine.com/engine"
	"kaijuengine.com/engine/systems/events"
	"kaijuengine.com/engine/ui"
	"kaijuengine.com/engine/ui/kui"
	"kaijuengine.com/engine/ui/markup/document"
	"kaijuengine.com/matrix"
	"kaijuengine.com/platform/hid"
	"kaijuengine.com/rendering/lighting"
)

const (
	watchTitle = iota
	watchActive
	watchPaused
	watchCredits
)

type letterControls struct {
	Dot, Instruction, Sound, Tile, Intaglio *ui.Panel
	Prompt, Caption, Note, Rubric           *ui.Label
}

// Player samples intent and presents the camera. Watch resolves walking
// surfaces and the two sides of an open joint before submitting the pose.
//
//kaiju:component byw.player
type Player struct {
	WalkSpeed     matrix.Float `field:"WalkSpeed" default:"3.2" clamp:"0.5,8"`
	TurnSpeed     matrix.Float `field:"TurnSpeed" default:"90" clamp:"20,180"`
	Sensitivity   matrix.Float `field:"Sensitivity" default:"1" clamp:"0.1,4"`
	FOV           matrix.Float `field:"FOV" default:"68" clamp:"48,95"`
	Volume        matrix.Float `field:"Volume" default:"0.9" clamp:"0,1"`
	Captions      bool         `field:"Captions" default:"true"`
	ReducedMotion bool         `field:"ReducedMotion"`
	HideHUD       bool         `field:"HideHUD"`
	RealTimeGI    bool         `field:"RealTimeGI" tip:"Prefer real-time diffuse GI on supported devices."`
	Quality       int          `field:"Quality" default:"2" clamp:"0,2"`
	Title         string       `field:"Title"`
	Letters       string       `field:"Letters"`
	Interval      string       `field:"Interval"`

	host                                   *engine.Host
	deactivation                           events.Id
	man                                    *ui.Manager
	doc, hudDoc, pauseDoc                  *document.Document
	letters                                letterControls
	interval                               intervalUI
	authored                               lighting.Profile
	gi                                     giOptions
	step, initial                          matrix.Vec3
	yaw, pitch, bob, phase                 matrix.Float
	releaseBob, restTime                   matrix.Float
	mode                                   int
	replay, armed, started, hadLock, dirty bool
	lockDelay                              float64
	web                                    webPacing
}

func (p *Player) Init(e *engine.Entity, h *engine.Host) {
	p.host = h
	if p.Title == "" {
		p.Title = playerWatchID
	}
	if p.Interval == "" {
		p.Interval = playerIntervalID
	}
	if p.Letters == "" {
		p.Letters = playerLettersID
	}
	p.loadPreferences()
	p.initial = e.Transform.ViewForward().Normal()
	p.Look(p.initial)
	p.Quality = min(2, max(0, p.Quality))
	if h.Window == nil {
		return
	}
	p.man = new(ui.Manager)
	p.man.Init(h)
	if runtime.GOOS == "js" {
		// Decode the HUD artwork with the title, before the player starts
		// moving. Keep it ready across pauses and checkpoint reloads.
		if hud, err := kui.Load(p.man, p.Letters, map[string]any{}, nil); err == nil {
			p.hudDoc = hud
			hud.Deactivate()
		}
		// Build the settings artwork while the loading page is still up.
		if pause, err := kui.Load(p.man, p.Interval, map[string]any{}, p.interval.actions()); err == nil {
			p.pauseDoc = pause
			pause.Deactivate()
		}
	}
	// Clear the requested lock even when blur and focus are both delivered
	// before the first frame in a returning browser tab.
	p.deactivation = h.Window.OnDeactivate.Add(func() {
		if !build.Ai_driver && p.mode == watchActive {
			p.release()
			p.mode = watchPaused
			p.dirty = true
		}
	})
	p.Pose(e.Transform.WorldPosition())
	p.dirty = true
}

func (p *Player) Destroy(ctx engine.Context) {
	if p.hudDoc != nil && p.hudDoc != p.doc {
		p.hudDoc.Destroy()
	}
	p.hudDoc = nil
	if p.pauseDoc != nil && p.pauseDoc != p.doc {
		p.pauseDoc.Destroy()
	}
	p.pauseDoc = nil
	p.release()
	if p.doc != nil {
		p.doc.Destroy()
		p.doc = nil
	}
	if p.man != nil {
		p.host.Window.OnDeactivate.Remove(p.deactivation)
	}
	p.man = nil
}

func (p *Player) Forward() matrix.Vec3 {
	c := matrix.Cos(p.pitch)
	return matrix.Vec3{matrix.Sin(p.yaw) * c, matrix.Sin(p.pitch), -matrix.Cos(p.yaw) * c}
}
func (p *Player) Step() matrix.Vec3 { return p.step }

func (p *Player) Look(direction matrix.Vec3) {
	if direction.Length() == 0 {
		return
	}
	d := direction.Normal()
	p.yaw = matrix.Atan2(d[0], -d[2])
	p.pitch = matrix.Asin(min(.998, max(-.998, d[1])))
	if p.host != nil && p.host.Window != nil {
		if v, ok := p.host.RenderViews.Default(); ok {
			v.ResetTemporalHistory()
		}
	}
}

func (p *Player) Pose(eye matrix.Vec3) {
	if p.host == nil {
		return
	}
	if !p.ReducedMotion {
		eye[1] += p.bob
	}
	c := p.host.PrimaryCamera()
	c.SetPositionAndLookAt(eye, eye.Add(p.Forward()))
}

func (p *Player) configureView() {
	h := p.host
	c := h.PrimaryCamera()
	c.SetFOV(float32(p.FOV))
	c.SetNearPlane(.045)
	c.SetFarPlane(500)
	if v, ok := h.RenderViews.Default(); ok {
		profile := p.authored
		if profile.MemoryMiB == 0 {
			return
		}
		quality := p.renderQuality()
		p.gi.apply(&profile, p.RealTimeGI, quality)
		if quality == 0 {
			profile.MemoryMiB = min(profile.MemoryMiB, 64)
			profile.Distance = min(profile.Distance, 92)
			profile.Near = min(profile.Near, 27)
			profile.Contact = 0
			profile.Detail = min(.5, profile.Detail)
			profile.MaxAnisotropy = 2
		}
		if runtime.GOOS == "js" {
			applyWebReflections(&profile.Reflections)
			profile.MemoryMiB = min(64, profile.MemoryMiB)
			profile.Near = min(profile.Near, 14)
			profile.Distance = min(profile.Distance, 48)
			profile.Cache = true
			scale := matrix.Float(1)
			if quality == 0 {
				profile.MemoryMiB = 32
				profile.Detail = .25
				profile.Distance = min(profile.Distance, 15)
				profile.MinRadius = 4
				profile.Near = min(profile.Near, 8)
				scale = matrix.Clamp(matrix.Float(426)/matrix.Float(max(1, h.Window.GameHeight())), .25, 1)
			} else if quality == 1 {
				profile.Detail = min(profile.Detail, .5)
			}
			v.SetWebWorldScale(scale)
			p.web.height = h.Window.GameHeight()
		}
		if err := v.SetLighting(profile); err != nil {
			slog.Warn("player lighting", "error", err)
		}
		if runtime.GOOS != "js" {
			v.SetTemporalAA(p.Quality > 0)
		}
	}
}

func (p *Player) release() {
	if p.host == nil || p.host.Window == nil || build.Ai_driver {
		return
	}
	w := p.host.Window
	if w.IsCursorLocked() {
		w.UnlockCursor()
		w.ShowCursor()
	}
	p.hadLock = false
}
func (p *Player) resume() {
	w := p.host.Window
	if !build.Ai_driver && w.IsFocused() && !w.IsMinimized() {
		w.LockCursorCenter()
		w.HideCursor()
	}
	p.lockDelay = 1.25
	p.hadLock = false
	p.mode = watchActive
	p.armed = false
	p.dirty = true
}
func (p *Player) Credits() {
	if p.mode != watchCredits {
		p.release()
		p.mode = watchCredits
		p.dirty = true
	}
}
func (p *Player) TakeReplay() bool {
	r := p.replay
	p.replay = false
	return r
}
func (p *Player) startOver() {
	saveWatch(nil)
	p.Look(p.initial)
	p.bob, p.releaseBob, p.restTime = 0, 0, 0
	p.phase = 0
	p.replay = true
	p.resume()
}

func (p *Player) settings() {
	k := p.host.Input
	choice := p.interval.choice
	p.interval.choice = ""
	pressed := func(name string) bool {
		if choice != "" {
			return choice == name
		}
		if !k.Pressed(name) {
			return false
		}
		if el, ok := p.doc.GetElementById(name); ok {
			p.interval.keypress(p.doc, el)
		}
		return true
	}
	switch {
	case pressed("sensitivityDown"):
		p.Sensitivity = max(.1, p.Sensitivity-.1)
	case pressed("sensitivityUp"):
		p.Sensitivity = min(4, p.Sensitivity+.1)
	case pressed("narrow"):
		p.FOV = max(48, p.FOV-2)
	case pressed("wide"):
		p.FOV = min(95, p.FOV+2)
	case pressed("quieter"):
		p.Volume = max(0, p.Volume-.1)
	case pressed("louder"):
		p.Volume = min(1, p.Volume+.1)
	case pressed("quality"):
		p.Quality = (p.renderQuality() + 1) % 3
		p.web.manual = true
	case pressed("illumination"):
		if !p.gi.canSwitch() {
			return
		}
		p.RealTimeGI = !p.RealTimeGI
	case pressed("motion"):
		p.ReducedMotion = !p.ReducedMotion
	case pressed("captions"):
		p.Captions = !p.Captions
	case pressed("restart"):
		if p.armed {
			p.startOver()
			return
		}
		p.armed = true
		p.showSettings()
		return
	case pressed("cancel"):
		p.armed = false
	default:
		return
	}
	p.armed = false
	p.savePreferences()
	p.configureView()
	p.showSettings()
}

// Tick returns true only while the watch is running.
func (p *Player) Tick(h *engine.Host, dt float64) bool {
	p.step = matrix.Vec3{}
	w, k := h.Window, h.Input
	if w == nil || k == nil {
		return false
	}
	if !p.started {
		if v, ok := h.RenderViews.Default(); ok {
			opts := v.Options()
			p.authored = opts.Lighting
			p.gi.baked = opts.ActiveProbeField() != nil
			if runtime.GOOS != "js" {
				caps := h.Window.GpuInstance.PrimaryDevice().RayTracingCapabilities()
				p.gi.software = caps.SoftwareGI
				p.gi.live = !caps.Forced && (caps.SoftwareGI || (caps.DeviceEnabled && caps.IndirectEnabled))
			}
		}
		p.configureView()
		p.started = true
	}
	click := w.Mouse.Pressed(hid.MouseButtonLeft) || w.Mouse.Released(hid.MouseButtonLeft)
	start := click || k.Pressed("begin")
	focus := build.Ai_driver || (w.IsFocused() && !w.IsMinimized())
	if runtime.GOOS == "js" && focus && (p.mode == watchTitle || p.mode == watchActive) {
		if p.web.observe(dt) || p.web.height != w.GameHeight() {
			p.configureView()
		}
	}
	switch p.mode {
	case watchTitle:
		if k.Pressed("pause") {
			p.mode = watchPaused
			p.dirty = true
		} else if focus && start {
			p.resume()
		}
	case watchActive:
		p.lockDelay -= dt
		locked := playerPointerLocked()
		if locked {
			p.hadLock = true
		}
		if !focus || k.Pressed("pause") || (!locked && (p.hadLock || p.lockDelay <= 0)) {
			p.release()
			p.mode = watchPaused
			p.dirty = true
		}
	case watchPaused:
		// A keycap consumes its own pointer gesture. A release over the
		// surrounding scene still resumes the watch and requests pointer lock.
		released := w.Mouse.Released(hid.MouseButtonLeft)
		resume := released && !p.interval.captured && p.interval.choice == ""
		if released || !focus {
			p.interval.captured = false
		}
		if focus && (resume || k.Pressed("begin") || (runtime.GOOS != "js" && k.Pressed("pause"))) {
			p.resume()
		} else if focus && p.doc != nil {
			p.settings()
			p.interval.prompt(p.doc, dt)
		}
	case watchCredits:
		if focus && start {
			p.startOver()
		}
	}
	if p.dirty {
		p.screen()
	}
	if p.mode != watchActive {
		return false
	}
	if k.Pressed("hud") {
		p.HideHUD = !p.HideHUD
	}
	p.walk(matrix.Float(min(.1, max(0, dt))))
	return true
}

func (p *Player) walk(dt matrix.Float) {
	k := p.host.Input
	motion := p.host.Window.Mouse.Delta()
	dx, dy := motion[0]+k.Value("lookX"), motion[1]+k.Value("lookY")
	horizontal := k.Value("lookRight") - k.Value("lookLeft")
	vertical := k.Value("lookUp") - k.Value("lookDown")
	p.yaw += matrix.Deg2Rad(.105*dx*p.Sensitivity + horizontal*p.TurnSpeed*dt)
	p.pitch += matrix.Deg2Rad(.105*dy*p.Sensitivity + vertical*p.TurnSpeed*dt)
	maxTilt := matrix.Deg2Rad(86)
	p.pitch = min(maxTilt, max(-maxTilt, p.pitch))
	movement := p.translation(k.Value("right")-k.Value("left"), k.Value("forward")-k.Value("back"), dt)
	p.step = movement
	p.updateBob(movement.Length(), dt)
}

// Settle in a fixed time. An exponential tail keeps changing the view
// matrix long after the last visible step, preventing static TAA sampling.
func (p *Player) updateBob(distance, dt matrix.Float) {
	p.phase += distance * 5.6
	if p.ReducedMotion {
		p.bob, p.releaseBob, p.restTime = 0, 0, 0
		return
	}
	if distance > 0 {
		goal := matrix.Float(.016) * matrix.Sin(p.phase)
		p.bob += (goal - p.bob) * min(1, dt*15)
		p.releaseBob, p.restTime = p.bob, 0
		return
	}
	const settle = matrix.Float(.09)
	p.restTime = min(settle, p.restTime+dt)
	left := 1 - p.restTime/settle
	p.bob = p.releaseBob * left * left
}

func (p *Player) translation(x, z, dt matrix.Float) matrix.Vec3 {
	s, c := matrix.Sin(p.yaw), matrix.Cos(p.yaw)
	delta := matrix.Vec3{c*x + s*z, 0, s*x - c*z}
	return delta.Scale(p.WalkSpeed * dt / max(1, delta.Length()))
}

func (p *Player) screen() {
	p.dirty = false
	if p.doc != nil {
		if p.doc == p.pauseDoc {
			p.interval.clearKey(p.doc)
			p.doc.Deactivate()
		} else if p.doc == p.hudDoc {
			p.doc.Deactivate()
		} else {
			p.doc.Destroy()
		}
		p.doc = nil
	}
	p.letters = letterControls{}
	p.interval = intervalUI{}
	if p.man == nil {
		return
	}
	id := p.Title
	data := map[string]any{}
	switch p.mode {
	case watchTitle:
		data["glints"] = !p.ReducedMotion
		if len(readWatch()) > 0 {
			data["begin"] = "Click to resume"
		}
	case watchCredits:
		data = map[string]any{"opening": false, "closing": true, "begin": "Click to play again"}
	case watchActive:
		id = p.Letters
	case watchPaused:
		id = p.Interval
	}
	var actions map[string]func(*document.Element)
	if p.mode == watchPaused {
		actions = p.interval.actions()
	}
	var err error
	if p.mode == watchActive && p.hudDoc != nil {
		p.doc = p.hudDoc
		p.doc.Activate()
	} else if p.mode == watchPaused && p.pauseDoc != nil {
		p.doc = p.pauseDoc
		p.doc.Activate()
	} else {
		p.doc, err = kui.Load(p.man, id, data, actions)
	}
	if err == nil && p.mode == watchPaused {
		err = p.bindInterval()
	}
	if err == nil && p.mode == watchActive {
		p.letters, err = kui.Bind[letterControls](p.doc)
		p.HUD("", "", "")
	}
	if err != nil {
		slog.Error("watch interface", "id", id, "error", err)
	}
}

func (p *Player) HUD(prompt, caption, note string) {
	if p.mode != watchActive || p.letters.Dot == nil {
		return
	}
	toggle := func(panel *ui.Panel, on bool) {
		e := panel.Base().Entity()
		if e.IsActive() != on {
			if on {
				e.Activate()
			} else {
				e.Deactivate()
			}
		}
	}
	l := p.letters
	toggle(l.Dot, !p.HideHUD && note == "")
	toggle(l.Instruction, !p.HideHUD && prompt != "")
	toggle(l.Sound, !p.HideHUD && p.Captions && caption != "")
	toggle(l.Tile, !p.HideHUD && note != "")
	// All strip widths live in Letters.kui. On a text change, choose the
	// smallest authored strip with room for the corresponding line.
	if l.Prompt.Text() != prompt {
		if elm, found := p.doc.GetElementById("instruction"); found {
			switch {
			case prompt == pickPrompt:
				p.doc.SetElementClasses(elm, "band", "instruction", "short", "afloat")
			case len(prompt) <= 21:
				p.doc.SetElementClasses(elm, "band", "instruction", "short")
			case len(prompt) <= 36:
				p.doc.SetElementClasses(elm, "band", "instruction", "compact")
			default:
				p.doc.SetElementClasses(elm, "band", "instruction")
			}
		}
		l.Prompt.SetText(prompt)
	}
	if l.Caption.Text() != caption {
		if elm, found := p.doc.GetElementById("sound"); found {
			if len(caption) <= 42 {
				p.doc.SetElementClasses(elm, "band", "sound", "echo")
			} else {
				p.doc.SetElementClasses(elm, "band", "sound")
			}
		}
		l.Caption.SetText(caption)
	}
	// Engraved addresses separate the text and its signature with a spaced slash.
	// Keep the maker's wording intact and use a second label for the signature.
	body, signature, signed := strings.Cut(note, "   /   ")
	toggle(l.Intaglio, !p.HideHUD && signed)
	if !signed {
		signature = "Hint"
	}
	l.Note.SetText(strings.TrimSpace(body))
	l.Rubric.SetText(strings.ToUpper(strings.TrimSpace(signature)))
}

// The browser may select a power-saving GPU even when a discrete GPU is
// available. Judge sustained presentation times on this device. Never save
// a transient downgrade or override a quality choice made in this session.
type webPacing struct {
	manual, limited              bool
	severe, frames, slow, height int
}

func (p *Player) renderQuality() int {
	if p.web.limited && !p.web.manual {
		return 0
	}
	return p.Quality
}

func (w *webPacing) observe(dt float64) bool {
	if w.manual || w.limited || dt <= 0 || dt > .25 {
		return false
	}
	// Avoid spending a full sampling window below 13 FPS at startup.
	if dt > .075 {
		w.severe++
	} else {
		w.severe = 0
	}
	if w.severe >= 5 {
		w.limited = true
		return true
	}
	w.frames++
	if dt > .034 {
		w.slow++
	}
	if w.frames < 10 {
		return false
	}
	w.limited = w.slow >= 7
	w.frames, w.slow = 0, 0
	return w.limited
}
