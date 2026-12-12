package update

import (
	"bytes"
	"crypto/sha256"
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"testing"
)

func TestFilter(t *testing.T) {
	data := []byte("new")
	a := asset{assetName, fmt.Sprintf("sha256:%x", sha256.Sum256(data)), "uploaded", 3}
	versions := []release{{"todobyjong-v90", false, false, []asset{a}}, {"digmoney-v3", false, false, []asset{a}}, {"digmoney-v5", false, true, []asset{a}}, {"digmoney-v4", true, false, []asset{a}}, {"digmoney-v2", false, false, []asset{a}}}
	if n, _ := newest(versions, 1); n != 3 {
		t.Fatal(n)
	}
	if n, _ := newest(versions, 7); n != 7 {
		t.Fatal(n)
	}
	path := filepath.Join(t.TempDir(), "game.exe")
	if err := os.WriteFile(path, []byte("old"), 0755); err != nil {
		t.Fatal(err)
	}
	u := Updater{}
	for _, s := range []string{"n", "bad", "new+"} {
		if u.install(path, bytes.NewBufferString(s), a) == nil {
			t.Fatal("bad digest accepted")
		}
		if old, _ := os.ReadFile(path); string(old) != "old" {
			t.Fatal("changed before verification")
		}
	}
}

// Run a temporary copy of this test executable to exercise Windows file
// sharing semantics, including a path with spaces and Korean characters.
func TestRunningSwap(t *testing.T) {
	exe, err := os.Executable()
	if err != nil {
		t.Fatal(err)
	}
	if os.Getenv("DIG_TEST_COPY") == exe {
		data, err := os.ReadFile(exe)
		if err != nil {
			t.Fatal(err)
		}
		a := asset{assetName, fmt.Sprintf("sha256:%x", sha256.Sum256(data)), "uploaded", int64(len(data))}
		if err = (&Updater{}).install(exe, bytes.NewReader(data), a); err != nil {
			t.Fatal(err)
		}
		return
	}
	copyPath := filepath.Join(t.TempDir(), "땅 파서 돈 벌기.exe")
	b, err := os.ReadFile(exe)
	if err != nil {
		t.Fatal(err)
	}
	if err = os.WriteFile(copyPath, b, 0755); err != nil {
		t.Fatal(err)
	}
	child := exec.Command(copyPath, "-test.run=^TestRunningSwap$")
	child.Env = append(os.Environ(), "DIG_TEST_COPY="+copyPath)
	if out, err := child.CombinedOutput(); err != nil {
		t.Fatalf("%s: %v", out, err)
	}
	for _, p := range []string{copyPath, copyPath + ".digmoney-previous"} {
		if d, err := os.ReadFile(p); err != nil || !bytes.Equal(d, b) {
			t.Fatal(p, err)
		}
	}
}
