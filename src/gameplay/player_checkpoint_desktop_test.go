//go:build !js && !ai_driver && (windows || linux || darwin)

package gameplay

import (
	"bytes"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func TestPlayerCheckpoint(t *testing.T) {
	root := t.TempDir()
	for _, v := range []string{"APPDATA", "XDG_CONFIG_HOME", "HOME"} {
		t.Setenv(v, root)
	}
	path, err := playerDataPath("watch")
	if err != nil || !strings.HasPrefix(path, root+string(os.PathSeparator)) {
		t.Fatalf("unexpected test directory %q", path)
	}
	for _, data := range [][]byte{nil, {1, 2, 3}, {4, 5}, nil} {
		saveWatch(data)
		if !bytes.Equal(readWatch(), data) {
			t.Fatalf("checkpoint mismatch %v", data)
		}
	}
	if _, err := os.Stat(path); !os.IsNotExist(err) {
		t.Fatalf("replay left checkpoint %q", path)
	}
	p := &Player{FOV: 68, Quality: 2, Sensitivity: 1, Volume: .4, ReducedMotion: true, RealTimeGI: true}
	p.savePreferences()
	q := &Player{}
	q.loadPreferences()
	if q.FOV != p.FOV || q.Quality != p.Quality || q.Volume != p.Volume || !q.ReducedMotion || !q.RealTimeGI {
		t.Fatal("preferences did not survive reload")
	}
	if err := writePlayerData("preferences", []byte(`{"Sensitivity":1,"FOV":68,"Quality":2}`)); err != nil {
		t.Fatal(err)
	}
	q.loadPreferences()
	if q.RealTimeGI {
		t.Fatal("pre-GI preferences should start in baked mode")
	}
	if err := os.WriteFile(filepath.Join(filepath.Dir(path), "preferences.bin"), []byte("{}"), 0600); err != nil {
		t.Fatal(err)
	}
	q.loadPreferences()
	if q.FOV != p.FOV {
		t.Fatal("invalid preference data replaced authored default")
	}
}
