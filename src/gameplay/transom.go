package gameplay

import (
	"kaijuengine.com/engine"
	"kaijuengine.com/matrix"
)

// An attenuated light behind the milk glass returns with the first reply.
// On the Stage the material's morning input is bound to Illumination.
//
//kaiju:component byw.transom
type Transom struct {
	Watch         engine.EntityId `field:"Watch" tip:"Duty engineer who hears the answering pipe."`
	Illumination  matrix.Float    `field:"Illumination" default:"0.08" clamp:"0,1" animate:"true" tip:"Resting value of the Hyalos morning response."`
	RiseTime      matrix.Float    `field:"RiseTime" default:"3.6" clamp:"0.28,20" tip:"Seconds for the full light to return after the first reply."`
	clock         *Watch
	dawn, initial matrix.Float
}

func (t *Transom) Start(ctx engine.Context) {
	t.initial = t.Illumination
	if e := ctx.Host.EntityById(t.Watch); e != nil {
		t.clock, _ = engine.GetComponent[Watch](e)
	}
}

func (t *Transom) Update(ctx engine.Context, dt matrix.Float) {
	w := t.clock
	if w == nil || w.p == nil || w.p.mode != watchActive {
		return
	}
	if !w.answered && w.echo <= w.AnswerDelay {
		if t.dawn > 0 {
			t.dawn = 0
			t.Illumination = t.initial
		}
		return
	}
	t.dawn = min(1, t.dawn+dt/max(.28, t.RiseTime))
	t.Illumination = t.initial + (.93-t.initial)*(t.dawn*t.dawn*(3-2*t.dawn))
}
