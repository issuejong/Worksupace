package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

func (v *View) adventurePanel() string {
	s := v.S
	l := &s.L
	i := v.Pick
	switch v.Tab {
	case events:
		for j, name := range game.Encounters {
			x, y := 21+j%2*136, 89+j/2*48
			k := 0
			if l.Events[j] > 0 {
				k = 2
			}
			if j == i {
				k = 1
			}
			v.btn(x, y, 131, 43, id("pick", j), name+" "+num(l.Events[j]), k)
		}
		v.Center(156, 292, Teal, Bold, fmt.Sprintf("사건 보관함   %d / 24", l.Pending()))
		v.Box(298, 88, 255, 112, 5, Ink)
		switch i {
		case 0, 2, 4, 6:
			v.Item(426, 131, []int{4, 0, 8, 3, 1, 6, 3, 8}[i], 3)
		case 1:
			v.Crystal(426, 134, 5, 3)
		case 3:
			v.Friend(426, 131, 6, 3, v.Tick)
		case 5:
			v.Oval(426, 135, 21, 27, 0xfff4d0)
			v.Oval(431, 126, 6, 8, Teal)
			v.Oval(418, 146, 6, 5, Teal)
		case 7:
			v.Leek(425, 131, 3)
			v.Star(451, 125, 7, Gold)
		}
		v.Center(426, 174, Cream, Bold, game.Encounters[i])
		if i == 0 {
			v.arrow(302, 219, 247, "암호   "+num(l.Guess))
		} else {
			msg := "발견 대기 중"
			if l.Events[i] > 0 {
				msg = "보관 중   " + num(l.Events[i]) + "개"
			}
			timer := map[int]int64{1: l.RichUntil, 3: l.SpaUntil, 6: l.SaleUntil}[i]
			if timer > l.Now {
				msg = "적용 중   " + clockText(l.Seconds(timer))
			}
			v.Center(426, 228, Teal, Bold, msg)
		}
		v.button(300, 274, 252, "event", "사건 해결", l.Events[i] > 0)
		if s.Work < game.At(20) {
			return "지하 20m부터 사건이 발생해요. 자동 채굴 중에도 모을 수 있어요."
		}
		return game.EncounterTips[i] + "  ·  다음 사건 " + num(int((90999-l.EventMS)/1000)) + "초"
	case boss:
		return v.bossPanel()
	case caves:
		for j, name := range game.Caves {
			v.pick(20+180*j, 87, 175, 30, j, name)
		}
		v.SecretBackdrop(i, v.Tick)
		for j := range 5 {
			x, y := 81+j*101, 201+(j*25+i*17)%23
			if l.Hidden[i]&(1<<j) != 0 {
				v.Star(x, y, 10, Gold)
				v.Center(x, y+20, Cream, Small, "발굴 완료")
				continue
			}
			v.Crystal(x, y, j+i*2, 2)
			if s.CaveOpen(i) {
				v.zone(x-36, y-32, 72, 65, "do:rock"+num(j))
				v.Center(x, y+26, Cream, Small, "채굴")
			}
		}
		msg := "잠김   ·   " + game.CaveHints[i]
		if s.CaveOpen(i) {
			msg = fmt.Sprintf("별조각 %d / 5    ·    광맥 한 곳당 부품 %d개", game.Count(l.Hidden[i]), i+1)
		}
		v.Center(288, 292, Teal, Bold, msg)
		return "광맥을 눌러 별조각을 모으세요. 다섯 조각을 맞추면 영웅 장비가 완성돼요."
	}
	return ""
}
func (c *Controller) adventureAct(a string) (string, bool) {
	s := c.S
	switch a {
	case "event":
		return s.ResolveEvent(c.Pick)
	case "startBoss", "practice":
		if c.Tab == boss && ((a == "startBoss" && s.StartBoss(c.Pick)) || (a == "practice" && s.StartPractice(c.Pick))) {
			c.NoticeEnd = 0
			c.Impact = 0
			return "", true
		}
	case "endBoss":
		if c.BossPlaying() {
			s.L.CancelRound()
			return "도전을 종료했어요. 언제든 다시 시작할 수 있어요.", true
		}
	default:
		for j := range 5 {
			if a == "rock"+num(j) {
				return s.SearchCave(c.Pick, j), true
			}
		}
	}
	return "도전 조건을 확인하세요.", false
}
