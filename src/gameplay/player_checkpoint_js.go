package gameplay

import (
	"encoding/base64"
	"fmt"
	"syscall/js"
)

// A sandboxed origin or full storage can reject access. The player can still
// finish in one session, including all in-memory room resets.
func readPlayerData(name string) (data []byte) {
	defer func() {
		if recover() != nil {
			data = nil
		}
	}()
	value := js.Global().Get("localStorage").Call("getItem", "byw."+name+".v1")
	if !value.Truthy() {
		return nil
	}
	text := value.String()
	if len(text) > 1400000 {
		return nil
	}
	b, err := base64.StdEncoding.DecodeString(text)
	if err != nil {
		return nil
	}
	return b
}

func writePlayerData(name string, data []byte) (err error) {
	defer func() {
		if e := recover(); e != nil {
			err = fmt.Errorf("browser local storage: %v", e)
		}
	}()
	storage := js.Global().Get("localStorage")
	key := "byw." + name + ".v1"
	if len(data) == 0 {
		storage.Call("removeItem", key)
	} else {
		storage.Call("setItem", key, base64.StdEncoding.EncodeToString(data))
	}
	return nil
}
