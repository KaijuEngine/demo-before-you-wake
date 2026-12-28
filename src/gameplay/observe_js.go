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
	b, _ := json.Marshal(w.State())
	js.Global().Set("krene", js.Global().Get("JSON").Call("parse", string(b)))
}
