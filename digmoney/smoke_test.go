package main

import (
	"github.com/hajimehoshi/ebiten/v2"
	"github.com/issuejong/Worksupace/digmoney/internal/ui"
	"log"
	"os"
	"path/filepath"
	"testing"
	"time"
)

type smoke struct {
	*app
	drawn int
}

func (s *smoke) Draw(screen *ebiten.Image) { s.app.Draw(screen); s.drawn++ }
func (s *smoke) Update() error {
	if s.drawn >= 3 {
		return ebiten.Termination
	}
	s.c.Step(time.Now().UnixMilli())
	if s.c.S.Work == 0 {
		s.c.Input("space", true, true, time.Now().UnixMilli())
	}
	s.c.Render()
	return nil
}

// macOS requires the native window to be created on the main OS thread.
func TestMain(m *testing.M) {
	if os.Getenv("DIG_WINDOW_TEST") == "1" {
		dir, err := os.MkdirTemp("", "digmoney-smoke")
		if err != nil {
			log.Fatal(err)
		}
		controller := ui.Open(filepath.Join(dir, "save.json"), time.Now().UnixMilli())
		s := smoke{app: &app{c: controller}}
		ebiten.SetWindowTitle("땅 파서 돈 벌기 · 실행 테스트")
		ebiten.SetRunnableOnUnfocused(true)
		err = ebiten.RunGame(&s)
		os.Remove(filepath.Join(dir, "save.json"))
		os.Remove(dir)
		if err != nil {
			log.Fatal(err)
		}
		if s.drawn < 3 || s.c.S.Money() != 10 || s.c.SaveError {
			log.Fatal("frame/save test failed")
		}
		log.Print("Native window, first dig, save and redraw passed")
	}
	os.Exit(m.Run())
}
