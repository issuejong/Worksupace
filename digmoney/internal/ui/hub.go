package ui

import (
	"fmt"
	"strconv"
	"strings"

	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

const ScreenHeight = Height + 44
const (
	town = iota
	house
	exchange
	staff
	pets
	forge
	events
	boss
	caves
	daily
	awards
	wardrobe
	assets
	automate
)

var options = [...]int{9, 4, 6, 9, 6, 6, 8, 12, 3, 3, 3, 7, 1, 1}
var sections = [...]int{town, staff, events, daily, automate, automate + 1}
var tabNames = [...]string{"부동산", "우리 집", "광물 거래소", "직업 · 파견", "펫 키우기", "장비 공방", "지하 사건", "보스 도전", "비밀 지역", "출석 · 미션", "업적", "칭호 · 의상", "자산 통계", "자동화 · 대량 구매"}

type Hub struct {
	Impact            int
	Tab, Pick, Option int
	Notice            string
	NoticeEnd         int
	Confirm           bool
	Mini              bool
}

func id(a string, i int) string   { return a + ":" + strconv.Itoa(i) }
func (v *View) report(msg string) { v.Notice = msg; v.NoticeEnd = v.Tick + 185 }
func (v *View) selectTab(i int) {
	v.Menu = "hub"
	v.Hub = Hub{Tab: i}
	l := &v.S.L
	switch i {
	case events:
		for j, n := range l.Events {
			if n > 0 {
				v.Pick = j
				break
			}
		}
	case staff:
		if l.Trip > 0 {
			v.Pick = l.Traveler
			v.Option = l.Trip - 1
		}
	case pets:
		v.Pick = max(0, l.Pet-1)
		if l.Incubating > 0 {
			v.Pick = l.Incubating - 1
		}
	case boss:
		v.Pick = min(v.S.Mine.Region, len(game.Sites)-1)
		if l.Boss > 0 {
			v.Pick = l.Boss - 1
		}
	case forge:
		v.Pick = max(0, l.Equipped-1)
	}
}
func (v *View) nav() {
	l := &v.S.L
	v.Rect(0, Height, Width, 44, Ink)
	for i, title := range []string{"마을", "동료", "모험", "기록", "자동화", "미니 창"} {
		x := 5 + i*95
		a := id("tab", sections[i])
		kind := 3
		if i == 5 {
			a = "mini"
			kind = 0
		} else if v.Menu == "hub" && v.Tab >= sections[i] && v.Tab < sections[i+1] {
			kind = 1
		}
		v.btn(x, Height+5, 91, 34, a, "", kind)
		y := Height + 21
		switch i {
		case 0:
			v.Box(x+11, y-4, 16, 14, 2, Brown)
			v.Rect(x+17, y+3, 5, 7, Cream)
			v.Line(x+8, y-3, x+19, y-12, 4, Ink)
			v.Line(x+19, y-12, x+30, y-3, 4, Ink)
		case 1:
			v.Friend(x+20, y, 1, 1, v.Tick)
		case 2:
			v.Crystal(x+19, y, 2, 1)
		case 3:
			v.Box(x+11, y-10, 17, 21, 2, Ink)
			v.Rect(x+14, y-8, 12, 16, Cream)
			v.Star(x+20, y, 4, Brown)
		case 4:
			v.Tool(x+19, y, 2, 1)
		case 5:
			v.Frame(x+8, y-8, 24, 17, Teal, Cream, Brown)
			v.Rect(x+20, y+1, 7, 4, Gold)
		}
		v.Center(x+56, y-5, Ink, Bold, title)
		dot := i == 1 && (l.Trip > 0 && l.Now >= l.Arrive || l.Incubating > 0 && l.Now >= l.HatchAt) || i == 2 && l.Pending() > 0 || i == 3 && (l.Day > l.CheckDay || l.TaskReady(0) || l.TaskReady(1) || l.TaskReady(2))
		if dot {
			v.Box(x+78, y-18, 13, 14, 4, Ink)
			v.Box(x+80, y-16, 9, 10, 3, 0xee4a49)
			v.Center(x+84, y-16, Cream, Small, "!")
		}
	}
}
func (v *View) drawHub() {
	s := v.S
	v.Rect(0, 0, Width, Height, Ink)
	v.Frame(5, 4, 566, 352, 0x925231, 0xe4aa5f, 0x613238)
	v.Panel(10, 76, 556, 272)
	v.Coin(24, 24, 1)
	v.Print(39, 19, Gold, Bold, 1, v.money(s.Cash()))
	v.Right(514, 20, Cream, Normal, s.L.Supplies())
	v.btn(531, 10, 30, 27, "close", "X", 0)
	for g := 0; g < 5; g++ {
		first, end := sections[g], sections[g+1]
		if v.Tab < first || v.Tab >= end {
			continue
		}
		w := 552 / (end - first)
		for i := first; i < end; i++ {
			kind := 0
			if v.Tab == i {
				kind = 1
			}
			v.btn(14+w*(i-first), 42, w-5, 29, id("tab", i), tabNames[i], kind)
		}
	}
	hint := ""
	switch v.Tab {
	case town, house, exchange:
		hint = v.townPanel()
	case staff, pets, forge:
		hint = v.teamPanel()
	case events, boss, caves:
		hint = v.adventurePanel()
	default:
		hint = v.recordPanel()
	}
	if v.NoticeEnd > v.Tick {
		hint = v.Notice
	}
	v.Box(19, 319, 538, 22, 4, Ink)
	v.Center(288, 325, Cream, Small, hint)
}
func (v *View) pick(x, y, w, h, index int, label string) {
	k := 0
	if v.Pick == index {
		k = 1
	}
	v.btn(x, y, w, h, id("pick", index), label, k)
}
func (v *View) arrow(x, y, w int, txt string) {
	v.btn(x, y, 34, 30, "do:prev", "<", 3)
	v.Center(x+w/2, y+9, Ink, Bold, txt)
	v.btn(x+w-34, y, 34, 30, "do:next", ">", 3)
}
func (v *View) option(x, y, w int, label string, i int) {
	k := 3
	if v.Option == i {
		k = 1
	}
	v.btn(x, y, w, 30, id("opt", i), label, k)
}
func (v *View) meter(x, y, w, a, b int) {
	v.Box(x, y, w, 10, 3, Ink)
	v.Rect(x+2, y+2, (w-4)*min(a, b)/max(1, b), 6, 0x42b98c)
}
func (c *Controller) hubAct(a string, now int64) bool {
	if a == "mini" {
		c.Mini = !c.Mini
		c.Menu = ""
		c.feedback(6)
		return true
	}
	op, arg, ok := strings.Cut(a, ":")
	if !ok {
		return false
	}
	if op != "do" && op != "tab" && op != "pick" && op != "opt" {
		return false
	}
	if op != "tab" && c.Menu != "hub" {
		return true
	}
	if op != "do" {
		n, err := strconv.Atoi(arg)
		if err != nil || n < 0 {
			return true
		}
		if op == "tab" {
			if n < len(tabNames) {
				c.selectTab(n)
			}
		} else if op == "pick" {
			if n >= options[c.Tab] {
				return true
			}
			c.Pick = n
			if c.Tab == house {
				slots := c.S.L.Placed
				if slots[n] > 0 {
					c.Option = slots[n] - 1
				} else {
					used := [5]bool{}
					for _, pos := range slots {
						used[pos] = true
					}
					for k := range 4 {
						if !used[k+1] {
							c.Option = k
							break
						}
					}
				}
			}
		} else if c.Tab == house && n < 4 {
			c.Option = n
		}
		c.Confirm = false
		c.NoticeEnd = 0
		c.feedback(6)
		return true
	}
	l := &c.S.L
	if arg == "next" || arg == "prev" {
		step := 1
		if arg == "prev" {
			step = -1
		}
		if c.Tab == staff {
			c.Option = (c.Option + step + len(game.Routes)) % len(game.Routes)
			return true
		}
		if c.Tab == events {
			l.Guess = (l.Guess + 10 + step) % 10
			c.NoticeEnd = 0
			return true
		}
		size := options[c.Tab]
		c.Pick = (c.Pick + size + step) % size
		c.Confirm = false
		c.NoticeEnd = 0
		c.feedback(6)
		return true
	}
	if arg == "bossHit" {
		if l.Boss != 0 && c.S.HitBoss() {
			c.Impact = c.Tick + 8
			c.feedback(4)
			if l.Boss == 0 {
				c.Save(now)
			}
		}
		return true
	}
	msg := ""
	applied := false
	switch c.Tab {
	case town, house, exchange:
		msg, applied = c.townAct(arg)
	case staff, pets, forge:
		msg, applied = c.teamAct(arg)
	case events, boss, caves:
		msg, applied = c.adventureAct(arg)
	default:
		msg, applied = c.recordAct(arg)
	}
	if applied {
		c.Save(now)
		c.feedback(7)
	} else {
		c.feedback(6)
	}
	if msg != "" {
		c.report(msg)
	}
	return true
}
func num(n int) string         { return fmt.Sprintf("%d", n) }
func clockText(s int64) string { return fmt.Sprintf("%02d:%02d:%02d", s/3600, s/60%60, s%60) }
func (s *View) button(x, y, w int, action, label string, ready bool) {
	kind := 2
	if !ready {
		kind = 4
	}
	s.btn(x, y, w, 32, "do:"+action, label, kind)
}

func (v *View) BossPlaying() bool { return v.Menu == "hub" && v.Tab == boss && v.S.L.Boss != 0 }
