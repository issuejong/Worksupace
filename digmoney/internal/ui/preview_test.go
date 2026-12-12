package ui

import (
	"fmt"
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
	for _, m := range []string{"home", "book", "clicker", "map"} {
		v.Menu = m
		snap("after-" + m)
	}

	s.Depart()
	v.Menu = ""
	v.Tick = 326
	for i := range 12 {
		s.Mine.Region = i
		s.Mine.Drill = i*10 + 5
		s.Mine.Plant = i*10 + 6
		s.Mine.Sales = float64(s.Mine.Site().Quota) * .62
		s.Mine.Cash = s.Mine.Sales * .12
		s.Clicker = min(4+i/2, 9)
		snap("mine" + fmt.Sprint(i))
	}
	for _, menu := range []string{"map", "museum", "orders", "crew", "survey", "stats", "settings", "book", "clicker"} {
		v.Menu = menu
		v.Page = 1
		snap("mine-" + menu)
	}
	s.Mine.Sales = float64(s.Mine.Site().Quota)
	s.Mine.Cash = s.Mine.Sales * .5
	v.Menu = ""
	snap("acquire")
	v.Menu = "travel"
	snap("travel")
	v.Menu = "feast"
	snap("feast")
}
