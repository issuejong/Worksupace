// Package update only accepts the game's numbered stable releases from
// its public repository. The digest is provided by GitHub over HTTPS.
package update

import (
	"crypto/sha256"
	"debug/buildinfo"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"net/http"
	"os"
	"path/filepath"
	"strconv"
	"strings"
	"sync"
	"time"
)

const (
	Ready     = "업데이트 완료 · 재실행 시 적용"
	repo      = "issuejong/Worksupace"
	prefix    = "digmoney-v"
	assetName = "Digmoney.exe"
	maxSize   = 96 << 20
)

type asset struct {
	Name, Digest, State string
	Size                int64
}
type release struct {
	Tag               string `json:"tag_name"`
	Draft, Prerelease bool
	Assets            []asset
}

var client = &http.Client{
	Timeout: 90 * time.Second,
	CheckRedirect: func(req *http.Request, via []*http.Request) error {
		h := req.URL.Hostname()
		if req.URL.Scheme != "https" || len(via) > 5 || !(h == "github.com" || h == "api.github.com" || strings.HasSuffix(h, ".githubusercontent.com")) {
			return errors.New("unexpected redirect")
		}
		return nil
	},
}

func newest(releases []release, current int) (int, asset) {
	best := current
	var file asset
	for _, r := range releases {
		if r.Draft || r.Prerelease {
			continue
		}
		ver, err := strconv.Atoi(strings.TrimPrefix(r.Tag, prefix))
		if err != nil || r.Tag != prefix+strconv.Itoa(ver) || ver <= best {
			continue
		}
		for _, a := range r.Assets {
			if a.Name == assetName && a.State == "uploaded" && a.Size > 0 && a.Size <= maxSize && strings.HasPrefix(a.Digest, "sha256:") && len(a.Digest) == 71 {
				best, file = ver, a
			}
		}
	}
	return best, file
}
func get(url string) (io.ReadCloser, error) {
	res, err := client.Get(url)
	if err != nil {
		return nil, err
	}
	if res.StatusCode != 200 {
		res.Body.Close()
		return nil, fmt.Errorf("HTTP %d", res.StatusCode)
	}
	return res.Body, nil
}
func check(current int) (int, asset, error) {
	for page := 1; page <= 10; page++ {
		body, err := get(fmt.Sprintf("https://api.github.com/repos/%s/releases?per_page=30&page=%d", repo, page))
		if err != nil {
			return 0, asset{}, err
		}
		var list []release
		err = json.NewDecoder(io.LimitReader(body, 4<<20)).Decode(&list)
		body.Close()
		if err != nil {
			return 0, asset{}, err
		}
		ver, file := newest(list, current)
		if ver > current || len(list) < 30 {
			return ver, file, nil
		}
		for _, r := range list {
			if strings.HasPrefix(r.Tag, prefix) && !r.Draft && !r.Prerelease {
				return current, asset{}, nil
			}
		}
	}
	return current, asset{}, nil
}

// Wait for a swap already in progress on window close. Never wait on network I/O.
type Updater struct {
	mu     sync.Mutex
	closed bool
}

func (u *Updater) Close() { u.mu.Lock(); u.closed = true; u.mu.Unlock() }
func (u *Updater) install(exe string, source io.Reader, file asset) error {
	f, err := os.CreateTemp(filepath.Dir(exe), ".digmoney-*.tmp")
	if err != nil {
		return err
	}
	defer os.Remove(f.Name())
	h := sha256.New()
	n, err := io.Copy(io.MultiWriter(f, h), io.LimitReader(source, file.Size+1))
	if err == nil {
		err = f.Sync()
	}
	closed := f.Close()
	if err != nil {
		return err
	}
	if closed != nil {
		return closed
	}
	if n != file.Size || fmt.Sprintf("sha256:%x", h.Sum(nil)) != file.Digest {
		return errors.New("invalid download")
	}
	if err = os.Chmod(f.Name(), 0755); err != nil {
		return err
	}
	u.mu.Lock()
	defer u.mu.Unlock()
	if u.closed {
		return errors.New("exiting")
	}
	backup := exe + ".digmoney-previous"
	if _, e := os.Lstat(backup); !os.IsNotExist(e) {
		return errors.New("backup exists")
	}
	if err = os.Rename(exe, backup); err != nil {
		return err
	}
	if err = os.Rename(f.Name(), exe); err != nil {
		return errors.Join(err, os.Rename(backup, exe))
	}
	return nil
}
func (u *Updater) Run(current int) string {
	exe, err := os.Executable()
	if err != nil {
		return "실행 파일 위치 확인 실패"
	}
	ver, file, err := check(current)
	if err != nil {
		return "업데이트 확인 실패 · 자동 재시도"
	}
	if ver <= current {
		return "최신 버전"
	}
	url := fmt.Sprintf("https://github.com/%s/releases/download/%s%d/%s", repo, prefix, ver, assetName)
	body, err := get(url)
	if err != nil {
		return "다운로드 실패 · 자동 재시도"
	}
	defer body.Close()
	if err = u.install(exe, body, file); err != nil {
		return "업데이트 실패 · 폴더 쓰기 권한 확인"
	}
	return Ready
}

// The previous binary is still in use until the player closes the window.
// Only remove a backup that identifies itself as this game.
func CleanPrevious() {
	exe, err := os.Executable()
	if err != nil {
		return
	}
	previous := exe + ".digmoney-previous"
	info, err := buildinfo.ReadFile(previous)
	if err == nil && info.Path == "github.com/issuejong/Worksupace/digmoney" {
		os.Remove(previous)
	}
}
