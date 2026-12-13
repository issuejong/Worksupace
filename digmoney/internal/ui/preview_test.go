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

	s.Mine.Region = 4
	s.Mine.Drill = 48
	s.Mine.Plant = 49
	s.Mine.Sales = 1.3e10
	s.Mine.Cash = 3.8e9
	l := &s.L
	l.Now = 1770000000000
	l.Day = 34
	l.Parts = 102
	l.Food = 12
	l.Eggs = 2
	l.Buildings = [9]int{1, 3, 1, 2, 1, 3, 1}
	l.House = 6
	l.Placed = [4]int{4, 1, 2, 3}
	l.Pet = 4
	l.Pets[3] = 7
	l.Title = 2
	l.Outfit = 2
	l.Ore = [6]int{3, 10, 0, 5, 6, 1}
	l.Gear[3][2] = 1
	l.Equipped = 4
	l.Events[0] = 2
	l.Events[3] = 1
	l.Trip = 2
	l.Arrive = l.Now + 312000
	l.Jobs[0] = 1
	l.Combo = 43
	l.Crit = 10
	l.Total[game.Taps] = 3429
	l.Total[game.Attends] = 6
	v.Menu = ""
	snap("life")
	for i, name := range []string{"estate", "home", "exchange", "team", "pets", "forge", "events", "boss", "caves", "daily", "awards", "outfit", "assets", "auto"} {
		v.selectTab(i)
		snap("hub-" + name)
	}
	for i := range 12 {
		v.selectTab(boss)
		v.Pick = i
		snap(fmt.Sprintf("boss-%d", i))
	}
	for i := range 3 {
		v.selectTab(caves)
		v.Pick = i
		snap(fmt.Sprintf("secret-%d", i))
	}
	for i := range 12 {
		v.selectTab(boss)
		v.Pick = i
		s.StartPractice(i)
		l.Duel.Seed = 22
		l.Now += 360
		if i == game.Cake {
			l.Duel.Stretch = l.Now - 870
		}
		if i == game.Cheese {
			l.Duel.First = 3
		}
		if i == game.Storm {
			l.Duel.Lane = 2
		}
		if i == game.Sun {
			l.Duel.Heat = 72
		}
		snap(fmt.Sprintf("round-%d", i))
		l.CancelRound()
	}
	v.selectTab(boss)
	v.Pick = 3
	s.StartBoss(3)
	snap("fighting")
	v.Mini = true
	v.Render()
	if dest := os.Getenv("DIG_PREVIEW"); dest != "" {
		f, err := os.Create(filepath.Join(dest, "mini.png"))
		if err != nil {
			t.Fatal(err)
		}
		defer f.Close()
		if err = png.Encode(f, v.miniCanvas.RGBA); err != nil {
			t.Fatal(err)
		}
	}
}
