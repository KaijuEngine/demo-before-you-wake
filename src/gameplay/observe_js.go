package gameplay

import (
	"encoding/json"
	"syscall/js"
)

var measure = js.Global().Get("URLSearchParams").New(js.Global().Get("location").Get("search")).Call("has", "watch").Bool()

func (w *Watch) publish() {
	if !measure {
		return
	}
	state := w.State()
	if view, ok := w.host.RenderViews.Default(); ok {
		// Report submitted probes, so a device fallback is visible to WebGPU playtests.
		state["probes"] = view.ProbeStats()
	}
	b, _ := json.Marshal(state)
	js.Global().Set("krene", js.Global().Get("JSON").Call("parse", string(b)))
}
