package ui

import (
	"path/filepath"
	"testing"

	"github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

func TestBossControls(t *testing.T) {
	now := int64(1789000000000)
	path := filepath.Join(t.TempDir(), "save.json")
	c := Open(path, now)
	c.Act(id("tab", boss), now)
	for i, rule := range game.Rules {
		if width := art.Measure(art.Normal, rule.Hint); width > 319 {
			t.Errorf("%s hint width %d", rule.Game, width)
		}
		c.Render()
		if !c.BrowsingBoss() || c.Pick != i || c.HitTest(110, 285) != "do:practice" {
			t.Fatal("practice locked", i)
		}
		c.Act("do:practice", now)
		if i == game.Vault {
			now += 1800
			c.Step(now)
		}
		c.Render()
		if !c.BossPlaying() || c.S.L.Boss != i+1 {
			t.Fatal("practice did not start", i)
		}
		for j := range rule.Buttons {
			action := c.HitTest(20+540*j/rule.Buttons+260/rule.Buttons, 285)
			if action != "do:bossKey"+num(j) {
				t.Errorf("boss %d key %d hit %q", i, j, action)
			}
		}
		if i == game.Cheese {
			c.Act(c.HitTest(219, 190), now)
			c.Save(now)
			now += 250
			c = Open(path, now)
			if c.ReadError || !c.BossPlaying() || c.Pick != i || c.S.L.Duel.First != 1 {
				t.Fatal("failed to resume active card game")
			}
			c.Render()
		}
		c.Act(c.HitTest(522, 98), now)
		if !c.BrowsingBoss() || c.SaveError {
			t.Fatal("failed to end practice", i)
		}
		c.Act("do:next", now)
	}
	if c.Pick != 0 {
		t.Fatal("boss list should wrap around")
	}
}
