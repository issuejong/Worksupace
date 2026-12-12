package ui

import (
	"github.com/issuejong/Worksupace/digmoney/internal/game"
	"image/png"
	"os"
	"path/filepath"
	"testing"
)

func TestPreview(t *testing.T) {
	s := game.New()
	v := Make(&s)
	snap := func(name string) {
		v.Render()
		if dest := os.Getenv("DIG_PREVIEW"); dest != "" {
			f, e := os.Create(filepath.Join(dest, name+".png"))
			if e != nil {
				t.Fatal(e)
			}
			if e = png.Encode(f, v.RGBA); e != nil {
				t.Fatal(e)
			}
			f.Close()
		}
	}
	snap("start")
	for range 80 {
		s.Dig()
	}
	s.Buy(true)
	snap("dig")
	for i, name := range []string{"store", "station", "bath", "moon", "end"} {
		for s.Zone() == i && !s.Done() {
			s.Advance(500)
			s.Dig()
			s.Buy(s.Tool > s.Helpers)
		}
		snap(name)
	}
	for _, m := range []string{"market", "bag", "settings", "stats", "crew", "item", "book", "offline"} {
		v.Index = 0
		v.Menu = m
		snap(m)
	}
	for i := range game.Items {
		s.Resolve(i, true)
	}
	s.GoHome()
	for _, m := range []string{"home", "confirm", "book"} {
		v.Menu = m
		snap("after-" + m)
	}
}
