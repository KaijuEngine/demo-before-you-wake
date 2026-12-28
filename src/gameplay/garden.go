package gameplay

import (
	"runtime"

	"kaijuengine.com/engine"
	animation "kaijuengine.com/engine_entity_data/engine_entity_data_animation"
	"kaijuengine.com/matrix"
)

// GardenDetail is reserved for the smallest static accents. Ground cover,
// flowers and pottery can sleep beyond their authored draw distance on the
// web. Larger trees, all silhouettes and gameplay objects stay resident.
//
//kaiju:component byw.garden
type GardenDetail struct {
	Range        matrix.Float `field:"Range" default:"17" clamp:"0,160" tip:"Web Low draw distance in metres. Zero keeps the detail in all views. Other presets extend this distance."`
	WindRange    matrix.Float `field:"WindRange" default:"11" clamp:"1,160" tip:"Distance at which the relative breeze animation can rest."`
	e            *engine.Entity
	animator     *animation.Player
	pos          matrix.Vec3
	hidden, held bool
}

type opening struct {
	entry  *engine.Entity
	portal *Portal
}
type horticulture struct {
	details           []*GardenDetail
	openings          []opening
	viewpoints        []matrix.Vec3
	eye               matrix.Vec3
	mode              int
	reduced, measured bool
	since             matrix.Float
}

func (g *horticulture) link(e *engine.Entity) {
	if plant, ok := engine.GetComponent[GardenDetail](e); ok {
		plant.e = e
		plant.pos = e.Transform.WorldPosition()
		g.details = append(g.details, plant)
	}
	if view, ok := engine.GetComponent[Portal](e); ok {
		g.openings = append(g.openings, opening{e, view})
	}
}

// Keep both sides of a joint dressed throughout an approach. Using every
// connected doorway within reach deliberately includes ones behind Nikos,
// so no foliage appears suddenly upon a turn. Ignore recursion.
func (g *horticulture) survey(w *Watch, dt matrix.Float) {
	g.since += dt
	quality, reduced := w.p.renderQuality(), w.p.ReducedMotion
	if g.measured && quality == g.mode && g.reduced == reduced && g.since < .21 && g.eye.Subtract(w.pos).LengthSquared() < .09 {
		return
	}
	g.since = 0
	g.measured, g.eye, g.mode, g.reduced = true, w.pos, quality, reduced
	g.viewpoints = append(g.viewpoints[:0], w.pos)
	for _, o := range g.openings {
		r := o.portal.Range + 1
		if o.portal.Exit == "" || !o.entry.IsActive() || o.entry.Transform.WorldPosition().Subtract(w.pos).LengthSquared() > r*r {
			continue
		}
		if other := w.host.EntityById(o.portal.Exit); other != nil && other.IsActive() {
			g.viewpoints = append(g.viewpoints, other.Transform.WorldPosition())
		}
	}
	for _, p := range g.details {
		d2 := p.pos.Subtract(w.pos).LengthSquared()
		for _, eye := range g.viewpoints[1:] {
			d2 = min(d2, p.pos.Subtract(eye).LengthSquared())
		}
		p.apply(d2, quality, reduced)
	}
}

func gardenDraw(distanceSq, limit matrix.Float, quality int, show bool) bool {
	if limit <= 0 {
		return true
	}
	if quality == 1 {
		limit *= 1.44
	}
	if quality >= 2 {
		limit *= 2.15
	}
	if show {
		limit += 1.2
	}
	return distanceSq <= limit*limit
}

func (p *GardenDetail) apply(d2 matrix.Float, quality int, reduced bool) {
	if runtime.GOOS == "js" && p.Range > 0 {
		show := gardenDraw(d2, p.Range, quality, !p.hidden)
		if p.hidden == show {
			if mesh := p.e.ShaderData(); mesh != nil {
				if show {
					mesh.Activate()
				} else {
					mesh.Deactivate()
				}
				p.hidden = !show
			}
		}
	}
	// The Stage can bind the animation player after the initial survey.
	// Retry missing players when revisiting the visibility ranges.
	if p.animator == nil {
		p.animator = animation.PlayerFor(p.e)
	}
	if p.animator != nil {
		// Small swaying plants invalidate a large part of the sun map every frame.
		// Hold their pose on Web Low while keeping the foliage and its shadow.
		stop := reduced || (runtime.GOOS == "js" && quality == 0) || p.hidden || d2 > p.WindRange*p.WindRange
		if stop && p.animator.Playing() {
			p.animator.Pause()
			p.held = true
		}
		if !stop && p.held {
			if p.animator.Resume() == nil {
				p.held = false
			}
		}
	}
}
