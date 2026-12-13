package ui

import (
	"github.com/issuejong/Worksupace/digmoney/internal/game"
	"path/filepath"
	"testing"
)

func TestHubJourney(t *testing.T) {
	now := int64(1789000000000)
	path := filepath.Join(t.TempDir(), "progress.json")
	c := Open(path, now)
	s := c.S
	l := &s.L
	click := func(action string) {
		t.Helper()
		c.Render()
		for _, item := range c.targets {
			if item.action != action {
				continue
			}
			x, y := item.bounds.Min.X+item.bounds.Dx()/2, item.bounds.Min.Y+item.bounds.Dy()/2
			if hit := c.HitTest(x, y); hit != action {
				t.Fatalf("wanted %s at %d,%d got %s", action, x, y, hit)
			}
			c.Act(action, now)
			if c.SaveError {
				t.Fatal("save failed after", action)
			}
			return
		}
		t.Fatalf("no button %q on %q tab %d", action, c.Menu, c.Tab)
	}
	click(id("tab", daily))
	click("do:checkin")
	click(id("tab", staff))
	click(id("tab", pets))
	click("do:egg")
	now += 60000
	c.Step(now)
	click("do:hatch")
	click("do:feed")
	if l.Pets[0] != 2 || l.Pet != 1 {
		t.Fatal("hatch")
	}
	click(id("tab", forge))
	click("do:craft")
	click("do:craft")
	click("do:fuse")
	click("do:equip")
	if l.Grade(0) != 1 || l.Equipped != 1 {
		t.Fatal("gear")
	}
	click("close")
	for !s.Done() {
		s.Dig()
		s.Buy(false)
	}
	for i := range game.Items {
		s.Resolve(i, true)
	}
	click("market")
	click("leek")
	click("depart")
	click(id("tab", town))
	click("do:invest")
	click("do:invest")
	if l.Buildings[0] != 2 {
		t.Fatal("property")
	}
	click("do:sellProperty")
	if l.Buildings[0] != 2 {
		t.Fatal("no confirmation")
	}
	click("do:sellProperty")
	if l.Buildings[0] != 0 {
		t.Fatal("unsold")
	}
	click(id("tab", house))
	click("do:move")
	click("opt:2")
	click("do:gift")
	if l.Placed[0] != 3 || l.House != 1 {
		t.Fatal("house")
	}
	l.Ore[0] = 5
	click(id("tab", exchange))
	click("do:ore0")
	click("do:autoSell")
	if l.Ore[0] != 0 || l.AutoSell != 1 {
		t.Fatal("warehouse")
	}
	click(id("tab", staff))
	click("pick:1")
	click("do:next")
	click("do:dispatch")
	if l.Trip != 2 || l.Traveler != 1 {
		t.Fatal("trip")
	}
	l.Events[0] = 1
	l.Code = 1
	click(id("tab", events))
	click("do:next")
	click("do:event")
	if l.Events[0] != 0 {
		t.Fatal("safe")
	}
	click(id("tab", caves))
	click("do:rock2")
	if l.Hidden[0] != 4 {
		t.Fatal("cave")
	}
	click(id("tab", daily))
	click(id("tab", awards))
	click("do:next")
	click("do:next")
	if c.Pick != 2 {
		t.Fatal("award page")
	}
	click(id("tab", wardrobe))
	click("do:next")
	click("do:title")
	click(id("tab", assets))
	click(id("tab", automate))
	click("do:quantity2")
	click("do:auto3")
	click("mini")
	c.Render()
	if !c.Mini || len(c.MiniPixels()) != MiniW*MiniH*4 || c.HitTest(12, 20) != "dig" {
		t.Fatal("mini window")
	}
	click("mini")
	if c.Mini || c.Menu != "" {
		t.Fatal("restore")
	}
	c.Save(now)
	check, err := game.Load(path)
	if err != nil || check != *s || check.L.Auto != 3 || check.L.Title != 1 || check.L.Batch != 2 {
		t.Fatal("settings lost", err)
	}
	now += 1800000
	c.Step(now)
	click("close")
	click(id("tab", staff))
	click("do:trip")
	if l.Trip != 0 {
		t.Fatal("trip payout")
	}
	s.Mine.Sales = float64(s.Mine.Site().Quota)
	click(id("tab", events))
	click(id("tab", boss))
	click("do:startBoss")
	for n := 0; n < 6 && c.BossPlaying(); n++ {
		now = l.Deadline - game.BossDuration + 450 + int64(n)*900
		c.Step(now)
		if c.BossPlaying() {
			click("do:bossKey0")
		}
	}
	if !l.Cleared(0) {
		t.Fatal("boss")
	}
}
