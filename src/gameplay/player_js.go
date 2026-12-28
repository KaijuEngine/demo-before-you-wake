package gameplay

import "syscall/js"

// The browser can release its pointer lock without sending an Escape key.
func playerPointerLocked() bool {
	doc := js.Global().Get("document")
	lock := doc.Get("pointerLockElement")
	return lock.Truthy() && doc.Get("activeElement").Equal(lock)
}
