package ui

import (
	"github.com/issuejong/Worksupace/digmoney/internal/game"
	"path/filepath"
	"testing"
)

func TestInteractive(t *testing.T) {
	path := filepath.Join(t.TempDir(), "save.json")
	now := int64(1000)
	c := Open(path, now)
	click := func(x, y int, want string) {
		t.Helper()
		c.Render()
		if got := c.HitTest(x, y); got != want {
			t.Fatalf("hit (%d,%d)=%q want %q", x, y, got, want)
		}
		c.Act(want, now)
	}
	if c.HitTest(184, 200) != "dig" {
		t.Fatal("no play area")
	}
	hold := func(n int) {
		t.Helper()
		for i := range n {
			now += 499
			c.Step(now)
			if i > 0 && c.Input("mouse", false, true, now) {
				t.Fatal("hold repeated early")
			}
			now++
			c.Step(now)
			if !c.Input("mouse", i == 0, true, now) {
				t.Fatalf("lost input #%d", i)
			}
		}
	}
	hold(20)
	click(467, 128, "tool")
	if c.S.Tool != 1 || c.S.Money() != 0 || c.Input("mouse", false, true, now+500) {
		t.Fatal("purchase / hold cancellation")
	}
	hold(15)
	click(45, 245, "found")
	if c.S.Money() != 300 || c.S.Work != game.At(5) || c.Input("space", true, true, now) {
		t.Fatal("item click also dug")
	}
	click(275, 224, "give")
	click(275, 287, "close")
	if c.S.Mult() != 1.05 {
		t.Fatal("missing bonus")
	}
	hold(24)
	click(454, 252, "hire")
	click(418, 317, "bag")
	before := c.S.Money()
	now += 1000
	c.Step(now)
	if c.S.Money()-before != 21 {
		t.Fatal("auto stopped in bag")
	}
	c.Save(now)
	now += 60000
	c = Open(path, now)
	if c.Menu != "offline" || c.Offline.Earned != 315 {
		t.Fatal(c.Offline)
	}
	c = Open(path, now)
	if c.Menu != "" || c.S.Money() != before+21+315 {
		t.Fatal("duplicate settlement")
	}
}
func TestRateLimitAndCancel(t *testing.T) {
	c := Open(filepath.Join(t.TempDir(), "save"), 1000)
	for i := range 10 {
		c.Input([]string{"space", "mouse"}[i%2], true, true, 1000+int64(i*40))
	}
	if c.S.Money() != 60 {
		t.Fatal(c.S.Money())
	}
	c.Cancel()
	if c.Input("mouse", false, true, 2500) {
		t.Fatal("resumed cancelled hold")
	}
}
func TestReturnAndTravel(t *testing.T) {
	path := filepath.Join(t.TempDir(), "save")
	now := int64(900)
	c := Open(path, now)
	for !c.S.Done() {
		c.S.Dig()
		c.S.Buy(false)
	}
	c.Act("market", now)
	c.Act("leek", now)
	c.Act("close", now)
	if c.Menu != "" || !c.S.Home {
		t.Fatal("lost home summary")
	}
	c.Act("market", now)
	cash := c.S.Money()
	c.Act("depart", now)
	c.Act("depart", now)
	c = Open(path, now)
	if !c.S.Mine.Active || c.S.Mine.Cash != float64(cash) || c.S.Work != game.Bottom || c.S.Seen != game.All || c.Menu != "" {
		t.Fatal("bad transition")
	}
	c.Render()
	if c.HitTest(188, 202) != "dig" || !c.Input("space", true, true, now) || c.S.Mine.Sales <= 0 {
		t.Fatal("mining not resumed")
	}
	c.Act("orders", now)
	before := c.S.Mine.Sales
	c.Step(now + 1000)
	if c.S.Mine.Sales <= before {
		t.Fatal("automation stopped")
	}
	c.Act("close", now+1000)
	c.Save(now + 1000)
	c = Open(path, now+28800000)
	if c.Menu != "offline" || c.Offline.Revenue <= 0 || !c.S.Mine.CanTravel() {
		t.Fatal(c.Offline)
	}
	c.Act("close", now+28800000)
	c.Act("travel", now+28800000)
	c.Act("travelNow", now+28800000)
	c = Open(path, now+28800000)
	if c.S.Mine.Region != 1 || c.S.Tool != 9 || c.S.Work != game.Bottom || c.Menu != "" {
		t.Fatal("lost upgrades")
	}
}

func TestClickerMusicAndSave(t *testing.T) {
	path := filepath.Join(t.TempDir(), "save")
	now := int64(1000)
	c := Open(path, now)
	for c.S.Depth() < 100 {
		c.S.Dig()
	}
	c.Render()
	c.Act(c.HitTest(256, 61), now)
	c.Render()
	if c.Menu != "clicker" || c.HitTest(244, 277) != "buyClick" {
		t.Fatal("purchase not accessible")
	}
	c.Act("buyClick", now)
	if c.S.Clicker != 1 || c.Menu != "" {
		t.Fatal("not enabled")
	}
	c.Act("settings", now)
	c.Render()
	c.Act(c.HitTest(381, 85), now)
	c.Act("close", now)
	c.Act("clicker", now)
	c.Act("toggleClick", now)
	c = Open(path, now)
	if !c.S.MusicOff || c.S.Silent || c.S.Clicks() != 0 || c.S.Clicker != 1 {
		t.Fatal("setting lost")
	}
	c.Act("clicker", now)
	c.Act("toggleClick", now)
	c.Act("close", now)
	c.Step(now + 2000)
	cash := c.S.Money()
	c.Step(now + 6000)
	if c.S.Money() != cash+50 {
		t.Fatal("replayed foreground time")
	}
}
func TestNumberFormats(t *testing.T) {
	for _, v := range []struct {
		x      float64
		region int
		want   string
	}{
		{10000, 0, "1만원"}, {122000000, 0, "1.22억원"}, {500000, 8, "50조원"}, {1200000000000, 11, "1200해원"},
	} {
		if got := scaled(v.x, v.region); got != v.want {
			t.Errorf("got %s, want %s", got, v.want)
		}
	}
}
