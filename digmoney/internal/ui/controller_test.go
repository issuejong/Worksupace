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
func TestReturnAndRestart(t *testing.T) {
	path := filepath.Join(t.TempDir(), "save")
	now := int64(900)
	c := Open(path, now)
	for !c.S.Done() {
		c.S.Dig()
		c.S.Buy(false)
	}
	c.Act("market", now)
	c.Act("leek", now)
	c.Act("confirm", now)
	c.Act("close", now)
	if c.Menu != "home" || !c.S.Home || c.S.Rebirths != 0 {
		t.Fatal("cancel failed")
	}
	c.Act("confirm", now)
	c.Act("restart", now)
	c.Act("restart", now)
	c = Open(path, now)
	if c.S.Mult() != 1.5 || c.S.Rebirths != 1 || c.S.Work != 0 || c.S.Seen != game.All {
		t.Fatal("bad restart")
	}
}
