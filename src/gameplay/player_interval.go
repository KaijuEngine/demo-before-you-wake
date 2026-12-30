package gameplay

import (
	"fmt"

	"kaijuengine.com/engine/ui"
	"kaijuengine.com/engine/ui/kui"
	"kaijuengine.com/engine/ui/markup/document"
)

// Keep the interval document mounted while the player adjusts a setting.
// This preserves the hovered and focused button and avoids reloading the artwork.
type intervalReadouts struct {
	SensitivityValue, FovValue, VolumeValue  *ui.Label
	QualityValue, MotionValue, CaptionsValue *ui.Label
	IlluminationValue, Guide, Confirm        *ui.Label
}

type intervalUI struct {
	readouts                         intervalReadouts
	hover, neutral, choice, keyboard string
	remaining                        float64
	captured                         bool
	key                              *document.Element
	classes                          []string
}

func (i *intervalUI) actions() map[string]func(*document.Element) {
	return map[string]func(*document.Element){
		"explain": func(el *document.Element) {
			i.hover = el.Attribute("data-help")
			i.remaining = 0
		},
		"clearHelp": func(el *document.Element) {
			if i.hover == el.Attribute("data-help") {
				i.hover = ""
			}
		},
		"settingDown": func(*document.Element) { i.captured = true },
		"adjust":      func(el *document.Element) { i.choice = el.Attribute("data-action") },
	}
}

func (p *Player) bindInterval() error {
	readouts, err := kui.Bind[intervalReadouts](p.doc)
	if err != nil {
		return err
	}
	p.interval.readouts = readouts
	p.interval.neutral = readouts.Guide.Text()
	p.showSettings()
	return nil
}

func (p *Player) showSettings() {
	r := p.interval.readouts
	if r.Guide == nil {
		return
	}
	on := func(v bool) string {
		if v {
			return "On"
		}
		return "Off"
	}
	r.SensitivityValue.SetText(fmt.Sprintf("%.0f%%", p.Sensitivity*100))
	r.FovValue.SetText(fmt.Sprintf("%.0f", p.FOV))
	r.VolumeValue.SetText(fmt.Sprintf("%.0f%%", p.Volume*100))
	label := []string{"Low", "Balanced", "High"}[p.Quality]
	if p.renderQuality() != p.Quality {
		label = "Auto (low)"
	}
	r.QualityValue.SetText(label)
	r.IlluminationValue.SetText(p.gi.label(p.RealTimeGI))
	if !p.gi.canSwitch() {
		if button, ok := p.doc.GetElementById("illumination"); ok {
			button.UI.Entity().Deactivate()
		}
	}
	r.MotionValue.SetText(on(p.ReducedMotion))
	r.CaptionsValue.SetText(on(p.Captions))
	if p.armed {
		r.Confirm.SetText("Confirm restart   /   Backspace cancels")
	} else {
		r.Confirm.SetText("Replay from the bath")
	}
}

func (i *intervalUI) clearKey(doc *document.Document) {
	if i.key != nil {
		doc.SetElementClasses(i.key, i.classes...)
		i.key = nil
		i.classes = nil
	}
}

func (i *intervalUI) keypress(doc *document.Document, el *document.Element) {
	i.clearKey(doc)
	i.key = el
	i.classes = append([]string(nil), el.ClassList()...)
	active := append([]string{"keydown"}, i.classes...)
	doc.SetElementClasses(el, active...)
	i.keyboard = el.Attribute("data-help")
	i.remaining = .72
}

func (i *intervalUI) prompt(doc *document.Document, dt float64) {
	if i.readouts.Guide == nil {
		return
	}
	i.remaining -= dt
	help := i.hover
	if i.remaining > 0 {
		help = i.keyboard
	} else {
		i.clearKey(doc)
	}
	if help == "" {
		help = i.neutral
	}
	i.readouts.Guide.SetText(help)
}
