// Offline Krene diffuse return baker. A batch of world triangles followed by
// surface positions and hemisphere normals, all little-endian float32s.
// No runtime dependency. Use lumen.py to build and run from the project root.
package main

import (
	"bufio"
	"encoding/binary"
	"fmt"
	"math"
	"os"
	"runtime"
	"sync"
	"sync/atomic"
	"time"

	"kaijuengine.com/matrix"
)

type v3 = matrix.Vec3
type f = matrix.Float
type raw struct{ A, B, C, Albedo v3 }
type sample struct{ P, N v3 }
type result struct{ Red, Green, Blue, Contact, Sky f }
type face struct{ p, u, v, col, n v3 }
type bounds struct{ lo, hi v3 }
type node struct {
	bounds
	left, right, at, count int
	axis                   int
}
type tree struct {
	nodes []node
	faces []face
}
type ray struct{ p, d, inv v3 }

const huge = f(1e23)

var sun = v3{.628, .391, -.673}.Normal()

func empty() bounds { return bounds{v3{huge, huge, huge}, v3{-huge, -huge, -huge}} }
func (b *bounds) grow(p v3) {
	for i := 0; i < 3; i++ {
		b.lo[i] = min(b.lo[i], p[i])
		b.hi[i] = max(b.hi[i], p[i])
	}
}
func (b *bounds) merge(c bounds) { b.grow(c.lo); b.grow(c.hi) }
func (b *bounds) area() f {
	s := b.hi.Subtract(b.lo)
	return s[0]*(s[1]+s[2]) + s[1]*s[2]
}
func centroid(t *face, i int) f { return t.p[i] + (t.u[i]+t.v[i])*(1./3.) }

func (tr *tree) build(start, end, depth int) int {
	idx := len(tr.nodes)
	tr.nodes = append(tr.nodes, node{})
	branch := node{bounds: empty(), at: start, count: end - start}
	points := empty()
	for i := start; i < end; i++ {
		t := &tr.faces[i]
		branch.grow(t.p)
		branch.grow(t.p.Add(t.u))
		branch.grow(t.p.Add(t.v))
		points.grow(t.p.Add(t.u.Add(t.v).Scale(1. / 3.)))
	}
	extent := points.hi.Subtract(points.lo)
	axis := 0
	if extent[1] > extent[axis] {
		axis = 1
	}
	if extent[2] > extent[axis] {
		axis = 2
	}
	if branch.count > 6 && depth < 50 && extent[axis] > 0.000002 {
		// Split on a binned surface-area estimate. A wide terrace and a small
		// flower in the same branch are much more expensive than two medium stones.
		const k = 10
		type bin struct {
			b     bounds
			count int
		}
		var bins [k]bin
		var cost [k - 1]f
		for i := range bins {
			bins[i].b = empty()
		}
		x0 := points.lo[axis]
		span := extent[axis]
		for i := start; i < end; i++ {
			t := &tr.faces[i]
			j := min(k-1, max(0, int((centroid(t, axis)-x0)*k/span)))
			b := &bins[j]
			b.count++
			b.b.grow(t.p)
			b.b.grow(t.p.Add(t.u))
			b.b.grow(t.p.Add(t.v))
		}
		l, r := empty(), empty()
		nl, nr := 0, 0
		for i := 0; i < k-1; i++ {
			a, b := &bins[i], &bins[k-1-i]
			if a.count != 0 {
				l.merge(a.b)
				nl += a.count
			}
			if b.count != 0 {
				r.merge(b.b)
				nr += b.count
			}
			if nl > 0 {
				cost[i] += l.area() * f(nl)
			}
			if nr > 0 {
				cost[k-2-i] += r.area() * f(nr)
			}
		}
		best := 0
		for i, c := range cost {
			if c < cost[best] {
				best = i
			}
		}
		split := x0 + span*f(best+1)/k
		mid := start
		for i := start; i < end; i++ {
			if centroid(&tr.faces[i], axis) < split {
				tr.faces[mid], tr.faces[i] = tr.faces[i], tr.faces[mid]
				mid++
			}
		}
		if mid <= start || mid >= end {
			mid = (start + end) >> 1
		}
		branch.axis = axis
		branch.left = tr.build(start, mid, depth+1)
		branch.right = tr.build(mid, end, depth+1)
		branch.count = 0
	}
	tr.nodes[idx] = branch
	return idx
}
func cast(p, d v3) ray {
	id := v3{}
	for i := range id {
		if matrix.Abs(d[i]) < 1e-11 {
			id[i] = 1e15
		} else {
			id[i] = 1 / d[i]
		}
	}
	return ray{p, d, id}
}
func (b *bounds) overlaps(r *ray, far f) bool {
	lo, hi := f(0), far
	for i := 0; i < 3; i++ {
		a, z := (b.lo[i]-r.p[i])*r.inv[i], (b.hi[i]-r.p[i])*r.inv[i]
		if a > z {
			a, z = z, a
		}
		if a > lo {
			lo = a
		}
		if z < hi {
			hi = z
		}
		if hi < lo {
			return false
		}
	}
	return true
}
func (t *face) distance(r *ray, limit f) f {
	pv := r.d.Cross(t.v)
	div := pv.Dot(t.u)
	if matrix.Abs(div) < 1e-10 {
		return limit
	}
	inv := 1 / div
	off := r.p.Subtract(t.p)
	u := off.Dot(pv) * inv
	if u < 0 || u > 1 {
		return limit
	}
	q := off.Cross(t.u)
	v := r.d.Dot(q) * inv
	if v < 0 || v+u > 1 {
		return limit
	}
	dist := t.v.Dot(q) * inv
	if dist < .00032 || dist >= limit {
		return limit
	}
	return dist
}
func (tr *tree) trace(r ray, far f, any bool) (*face, f) {
	var stack [64]int
	top := 1
	var hit *face
	for top > 0 {
		top--
		i := stack[top]
		n := &tr.nodes[i]
		if !n.overlaps(&r, far) {
			continue
		}
		if n.count == 0 {
			a, b := n.left, n.right
			if r.d[n.axis] < 0 {
				a, b = b, a
			}
			stack[top], stack[top+1] = b, a
			top += 2
			continue
		}
		for j := n.at; j < n.at+n.count; j++ {
			t := &tr.faces[j]
			d := t.distance(&r, far)
			if d < far {
				hit, far = t, d
				if any {
					return hit, far
				}
			}
		}
	}
	return hit, far
}

func hemisphere(n int) []v3 {
	result := make([]v3, n)
	for i := range result {
		a := float64(i) * 2.399963229728653
		r := (float64(i) + .5) / float64(n)
		result[i] = v3{f(math.Cos(a) * math.Sqrt(r)), f(math.Sin(a) * math.Sqrt(r)), f(math.Sqrt(1 - r))}
	}
	return result
}
func (tr *tree) gather(s sample, dirs []v3, local bool) result {
	n := s.N.Normal()
	t := v3{0, 1, 0}
	if matrix.Abs(n[1]) > .96 {
		t = v3{1, 0, 0}
	}
	x := n.Cross(t).Normal()
	y := n.Cross(x)
	origin := s.P.Add(n.Scale(.0027))
	far := f(54)
	if local {
		far = .85
	}
	var radiance v3
	var blocked, sky f
	for _, h := range dirs {
		d := x.Scale(h[0]).Add(y.Scale(h[1])).Add(n.Scale(h[2]))
		surface, dist := tr.trace(cast(origin, d), far, false)
		if surface == nil {
			sky += max(0, d[1])
			continue
		}
		blocked += 1 / (1 + dist*dist*16)
		if local {
			continue
		}
		// Cosine importance sampling already integrates the receiving cosine
		// and the Lambert factor. Count direct sunlight only on visible hits.
		// The viewer's own direct light is never included.
		cos := surface.n.Dot(sun)
		if cos <= 0 || surface.n.Dot(d) > 0 {
			continue
		}
		p := origin.Add(d.Scale(dist)).Add(surface.n.Scale(.0038))
		if occluder, _ := tr.trace(cast(p, sun), 82, true); occluder != nil {
			continue
		}
		radiance = radiance.Add(surface.col.Scale(cos))
	}
	div := f(1) / f(len(dirs))
	return result{radiance[0] * div, radiance[1] * div, radiance[2] * div, 1 - blocked*div, sky * div}
}
func check(e error) {
	if e != nil {
		panic(e)
	}
}
func main() {
	if len(os.Args) != 3 {
		panic("usage: lumen in.bin out.bin")
	}
	reader, e := os.Open(os.Args[1])
	check(e)
	defer reader.Close()
	input := bufio.NewReaderSize(reader, 4194304)
	read := func(p any) { check(binary.Read(input, binary.LittleEndian, p)) }
	var ns, nq, nd, local uint32
	read(&ns)
	read(&nq)
	read(&nd)
	read(&local)
	read(&sun)
	if ns > 10000000 || ns == 0 || nq > 6000000 || nd > 4096 || nd < 1 {
		panic("invalid job bounds")
	}
	sun = sun.Normal()
	start := time.Now()
	tr := tree{nodes: make([]node, 0, ns), faces: make([]face, ns)}
	block := make([]raw, 16384)
	for i := 0; i < int(ns); i += len(block) {
		b := block[:min(len(block), int(ns)-i)]
		read(b)
		for j, q := range b {
			u, v := q.B.Subtract(q.A), q.C.Subtract(q.A)
			tr.faces[i+j] = face{q.A, u, v, q.Albedo, u.Cross(v).Normal()}
		}
	}
	points := make([]sample, nq)
	read(points)
	tr.build(0, int(ns), 0)
	fmt.Printf("%d faces, %d nodes in %s. %d × %d probes\n", ns, len(tr.nodes), time.Since(start), nq, nd)
	var wg sync.WaitGroup
	var cursor atomic.Int64
	results := make([]result, nq)
	directions := hemisphere(int(nd))
	threads := min(16, runtime.GOMAXPROCS(0))
	for k := 0; k < threads; k++ {
		wg.Add(1)
		go func() {
			defer wg.Done()
			for {
				base := int(cursor.Add(96)) - 96
				if base >= len(points) {
					break
				}
				for i := base; i < min(base+96, len(points)); i++ {
					results[i] = tr.gather(points[i], directions, local != 0)
				}
			}
		}()
	}
	wg.Wait()
	out, e := os.Create(os.Args[2])
	check(e)
	for i := 0; i < len(results); i += 8192 {
		check(binary.Write(out, binary.LittleEndian, results[i:min(i+8192, len(results))]))
	}
	check(out.Close())
	fmt.Println("elapsed", time.Since(start))
}

