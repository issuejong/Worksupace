package ui

import (
	"fmt"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
	"math/bits"
	"strconv"
	"strings"
)

type Controller struct {
	*View
	path                      string
	saved, nextHit, lastFrame int64
	holding                   string
	beforeItem, beforeAway    string
	compare                   int
	recent                    []int64
	Sound                     func(int)
}

func Open(path string, now int64) *Controller {
	s, err := game.Load(path)
	if err != nil {
		s = game.New()
	}
	c := &Controller{View: Make(&s), path: path, lastFrame: now, Sound: func(int) {}}
	c.ReadError = err != nil
	if err == nil {
		c.Resume(now)
		if s.L.Boss != 0 {
			c.selectTab(boss)
		}
		if c.Menu == "" && s.Done() && !s.Mine.Active {
			c.Act("market", now)
		}
	}
	c.Render()
	return c
}
func (c *Controller) Save(now int64) {
	if c.ReadError {
		return
	}
	c.saved = now
	c.SaveError = c.S.Save(c.path, now) != nil
}
func (c *Controller) Resume(now int64) {
	c.lastFrame = now
	c.Cancel()
	if c.ReadError {
		return
	}
	report := c.S.Resume(now)
	c.Save(now)
	if c.Mini || c.BossPlaying() {
		return
	}
	if report.Distance > 0 || report.Revenue > 0 || report.Earned > 0 {
		if c.Menu != "offline" {
			c.beforeAway = c.Menu
		}
		c.Offline = report
		c.Menu = "offline"
	}
}
func (c *Controller) feedback(id int) {
	if !c.S.Silent {
		c.Sound(id)
	}
}
func (c *Controller) advance(now int64, manual bool) {
	s := c.S
	prev := *s
	if !manual {
		s.TickLife(now, false)
		if prev.L.Pending() < s.L.Pending() {
			c.Notify("새 사건! 모험 메뉴를 열어 보세요.")
		}
		if prev.L.Boss != 0 {
			if s.L.Boss == 0 {
				c.bossEnd(now)
			} else if c.BossPlaying() {
				c.bossEffect(prev.L.Duel)
			}
		}
		if s.L.Auto != 0 && now/500 != c.lastFrame/500 && s.Automate() > 0 {
			c.Save(now)
		}
	}
	if s.Mine.Active {
		if manual {
			s.Strike(now)
			if c.Tick-c.Hit > 18 {
				c.Profit = 0
			}
			c.Profit += s.Mine.Cash - prev.Mine.Cash
			c.Hit = c.Tick
			c.feedback(5)
		} else {
			s.Advance(now - c.lastFrame)
			c.lastFrame = now
		}
		if n := s.Mine.OrdersDone(); n != prev.Mine.OrdersDone() {
			msg := game.Orders[n-1] + " 완료! 훈련권 +1"
			if n == 5 {
				msg = "계약 완료! 광산을 인수하세요."
			} else if n%2 == 0 && s.Mine.Region < len(game.Sites) {
				msg = s.Mine.Site().Finds[n/2-1] + " 발견! 훈련권 +1"
			}
			c.Notify(msg)
			c.feedback(7)
			c.Save(now)
		}
		return
	}
	if manual {
		s.Strike(now)
		value := (s.Mined - prev.Mined) / game.Unit
		if c.Tick-c.Hit > 18 {
			c.Amount = 0
		}
		c.Amount += value
		c.Hit = c.Tick
		c.feedback(min(s.Tool, 5))
		if c.compare > 0 {
			old := game.Power[c.compare-1] * prev.Layer().Rate * prev.Mult20() / 20
			c.Notify(fmt.Sprintf("한 삽  %s → %s", won(old), won(value)))
			c.compare = 0
		}
		if prev.Work == 0 {
			c.Notify(game.Layers[0].Intro)
		}
	} else {
		s.Advance(now - c.lastFrame)
		c.lastFrame = now
	}
	if s.Pending != prev.Pending {
		i := bits.Len16(s.Pending^prev.Pending) - 1
		c.Notify(game.Items[i].Name + " 발견! 물건을 눌러 보세요.")
		c.feedback(7)
	}
	if s.Rewarded != prev.Rewarded {
		c.Notify("답례 봉투  +" + won(s.Tips-prev.Tips))
		c.feedback(7)
	}
	if prev.Zone() != s.Zone() {
		c.Notify(s.Layer().Intro)
		if s.Zone() == 2 && s.Clicker == 0 {
			c.Notify("오토클리커 해금! 우측 위에서 구매하세요.")
		}
		c.feedback(7)
	}
	if !prev.Done() && s.Done() {
		c.Cancel()
		if c.Menu == "" {
			if !c.Mini {
				c.Menu = "market"
			}
		}
		c.feedback(7)
	}
	if prev.Zone() != s.Zone() || prev.Pending != s.Pending || prev.Rewarded != s.Rewarded || prev.Done() != s.Done() || prev.Work == 0 && s.Work != 0 {
		c.Save(now)
	}
}
func (c *Controller) Step(now int64) {
	if c.ReadError {
		return
	}
	c.Tick++
	if now-c.lastFrame > 3000 {
		c.S.SavedAt = max(c.lastFrame, c.S.SavedAt)
		c.Resume(now)
		return
	}
	c.advance(now, false)
	if now-c.saved >= 5000 || now < c.saved {
		c.Save(now)
	}
}
func (c *Controller) close() {
	switch c.Menu {
	case "item":
		c.Menu = c.beforeItem
	case "travel":
		c.Menu = "orders"
	case "offline":
		c.Menu = c.beforeAway
		if c.S.Done() && !c.S.Home {
			c.Menu = "market"
		}
	default:
		c.Menu = ""
	}
}
func (c *Controller) Act(a string, now int64) {
	c.Cancel()
	if a == "" || c.ReadError {
		return
	}
	s := c.S
	if c.hubAct(a, now) {
		return
	}
	switch {
	case a == "retry":
		c.Save(now)
		return
	case a == "locked":
		c.Notify("조금 더 파면 살 수 있어요!")
		return
	case a == "close":
		c.close()
	case a == "found" || strings.HasPrefix(a, "item"):
		i := bits.Len16(s.Pending) - 1
		if a != "found" && len(a) == 5 {
			i = int(a[4] - '0')
		}
		if i < 0 || i >= len(game.Items) || s.Seen&(1<<i) == 0 {
			return
		}
		c.beforeItem = c.Menu
		c.Index = i
		c.Menu = "item"
	case a == "tool" || a == "hire":
		if s.BuyMany(a == "hire", game.BatchSize[s.L.Batch]) == 0 {
			return
		}
		if a == "tool" {
			c.compare = s.Tool
			c.Notify(game.Tools[s.Tool] + " 장착!")
		} else {
			c.Notify(game.Crew[s.Helpers] + " 합류!  초당 +" + won((game.Auto[s.Helpers]-game.Auto[s.Helpers-1])*s.Layer().Rate*s.Mult20()/20))
		}
		c.Save(now)
		c.feedback(7)
		return
	case a == "give" || a == "sell":
		if c.Menu != "item" || !s.Resolve(c.Index, a == "give") {
			return
		}
		if a == "sell" {
			c.close()
			c.Notify("판매 완료  +" + won(game.Items[c.Index].Value))
		}
		c.Save(now)
		c.feedback(7)
		return
	case a == "market":
		if !s.Done() || s.Mine.Active {
			return
		}
		c.Menu = "market"
		if s.Home {
			c.Menu = "home"
		}
	case a == "leek":
		if c.Menu != "market" || !s.GoHome() {
			return
		}
		c.Menu = "home"
		c.Save(now)
		c.feedback(7)
		return
	case a == "depart":
		if c.Menu != "home" || !s.Depart() {
			return
		}
		c.enterSite(now)
		return
	case a == "travelNow":
		if c.Menu != "travel" || !s.Travel() {
			return
		}
		c.enterSite(now)
		if s.Mine.Region == len(game.Sites) {
			c.Menu = "feast"
		}
		return
	case a == "drill" || a == "plant":
		if s.BuyMany(a == "plant", game.BatchSize[s.L.Batch]) == 0 {
			return
		}
		c.feedback(7)
		c.Save(now)
		return
	case a == "buyClick":
		if c.Menu != "clicker" || !s.BuyClick() {
			return
		}
		c.Menu = ""
		c.Notify(fmt.Sprintf("오토클리커 가동! 초당 %d회", s.Clicker))
		c.Save(now)
		c.feedback(7)
		return
	case a == "toggleClick":
		if s.Clicker == 0 {
			return
		}
		s.PausedClick = !s.PausedClick
		c.Save(now)
	case a == "boost":
		if !s.Boost() {
			return
		}
		c.Notify(fmt.Sprintf("황금 광맥! %d초 동안 채굴 %d배", s.BoostSeconds(), s.BoostFactor()))
		c.Save(now)
		c.feedback(7)
		return
	case a == "recover":
		if c.Menu != "item" || !s.Recover(c.Index) {
			return
		}
		c.Save(now)
		c.feedback(7)
		return
	case a == "survey":
		s.Mine.Rescan()
		c.Menu = "survey"
	case a == "rescan":
		if !s.Mine.Rescan() {
			return
		}
		c.Save(now)
	case strings.HasPrefix(a, "probe:") || strings.HasPrefix(a, "train:"):
		op, arg, _ := strings.Cut(a, ":")
		i, err := strconv.Atoi(arg)
		if err != nil {
			return
		}
		if op == "probe" {
			if c.Menu != "survey" || !s.Probe(i) {
				return
			}
		} else if c.Menu != "crew" || !s.Mine.Train(i) {
			return
		}
		c.Save(now)
		c.feedback(7)
		return
	case a == "map" || a == "museum":
		c.Page = min(s.Mine.Region/6, 1)
		c.Menu = a
	case a == "flip":
		c.Page = 1 - c.Page
	case a == "music":
		s.MusicOff = !s.MusicOff
		c.Save(now)
	case a == "lockedMine":
		c.Notify("매출이 쌓이면 강화할 수 있어요.")
		return
	case a == "sound" || a == "shake" || a == "vibrate":
		switch a {
		case "sound":
			s.Silent = !s.Silent
		case "shake":
			s.Still = !s.Still
		case "vibrate":
			s.NoVibration = !s.NoVibration
		}
		c.Save(now)
	default:
		c.Menu = a
	}
	c.feedback(6)
}
func (c *Controller) enterSite(now int64) {
	c.Menu = ""
	c.compare = 0
	c.Amount = 0
	c.Profit = 0
	c.Hit = c.Tick - 90
	c.Notify(c.S.Mine.Site().Story)
	c.Save(now)
	c.feedback(7)
}
func (c *Controller) Cancel() { c.holding = "" }

// A single source owns a hold. Repeated input cannot bypass the rolling
// one-second limit by alternating mouse, keyboard, and controller.
func (c *Controller) Input(source string, pressed, held bool, now int64) bool {
	if c.ReadError || c.Menu != "" || c.S.Done() && !c.S.Mine.Active {
		c.Cancel()
		return false
	}
	if !held || source == "" {
		c.Cancel()
		return false
	}
	if pressed {
		c.holding = source
	} else if c.holding != source || now < c.nextHit {
		return false
	}
	c.nextHit = now + 500
	for len(c.recent) > 0 && now-c.recent[0] >= 1000 {
		c.recent = c.recent[1:]
	}
	if len(c.recent) >= 6 {
		return false
	}
	c.recent = append(c.recent, now)
	c.advance(now, true)
	return true
}
