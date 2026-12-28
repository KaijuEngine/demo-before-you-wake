//go:build !js

package gameplay

import (
	"encoding/json"
	"os"
	"path/filepath"
	"testing"

	"kaijuengine.com/engine/assets"
	"kaijuengine.com/matrix"
	"kaijuengine.com/platform/audio"
)

// Decode the actual Content WAVs through the same mixer as Play, then check
// panning with the recording that moves when the water is diverted.
func TestSanctuaryReel(t *testing.T) {
	dir := filepath.Join("..", "..", "Content", "Audio")
	var reel struct {
		Files map[string]struct {
			ID string `json:"id"`
		} `json:"files"`
	}
	var refs map[string]string
	for file, dst := range map[string]any{
		filepath.Join(dir, ".kaiju.json"):                       &reel,
		filepath.Join("..", "..", "tools", "audio_fields.json"): &refs,
	} {
		b, err := os.ReadFile(file)
		if err != nil {
			t.Fatal(err)
		}
		if err = json.Unmarshal(b, dst); err != nil {
			t.Fatal(err)
		}
	}
	if len(refs) != 26 {
		t.Fatalf("expected 26 cues, got %d", len(refs))
	}
	device, err := audio.NewCapture(48000, 2)
	if err != nil {
		t.Fatal(err)
	}
	defer device.Close()
	for name, ref := range refs {
		f := name + ".wav"
		if ref == "" || reel.Files[f].ID != ref {
			t.Fatalf("stale clip reference %s", name)
		}
		b, err := os.ReadFile(filepath.Join(dir, f))
		if err != nil {
			t.Fatal(err)
		}
		clip, err := device.LoadSound(assets.NewMockDB(map[string][]byte{ref: b}), ref)
		if err != nil {
			t.Fatalf("%s decode: %v", name, err)
		}
		if clip.Length() < .2 {
			t.Fatalf("%s too short", name)
		}
	}
	device.SetListener(matrix.Vec3Zero(), matrix.Vec3Forward(), matrix.Vec3Up())
	fall, _ := device.SoundById(refs["falling"])
	voice := device.Play3D(fall, matrix.Vec3{-3, 0, 0}, 2, 26, .41, true)
	if voice == 0 {
		t.Fatal("missing waterfall voice")
	}
	energy := func() (int64, int64) {
		device.Update3D()
		device.PullMix(1024)
		pcm, ok := device.PullMix(8192)
		if !ok {
			t.Fatal("mixer unavailable")
		}
		var e [2]int64
		for i, v := range pcm {
			e[i%2] += int64(v) * int64(v)
		}
		return e[0], e[1]
	}
	l1, r1 := energy()
	device.Move3D(voice, matrix.Vec3{3, 0, 0}, 2, 26, .41)
	l2, r2 := energy()
	t.Logf("26 clips decoded. Stereo energy L,R before diversion %d,%d and after %d,%d", l1, r1, l2, r2)
	if l1 <= r1 || l2 >= r2 {
		t.Fatal("source did not cross listener")
	}
	device.Move3D(voice, matrix.Vec3{34, 0, 0}, 2, 26, .41)
	l3, r3 := energy()
	if l3+r3 > 0 {
		t.Fatal("outside water radius still audible")
	}
}
