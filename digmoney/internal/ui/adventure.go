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
		if l.Boss > 0 {
			i = l.Boss - 1
			v.Center(288, 96, Ink, Bold, game.BossNames[i]+"    "+num(int(l.Seconds(l.Deadline)))+"초")
		} else {
			v.arrow(25, 86, 525, num(i+1)+". "+game.Sites[i].Name+"   ·   "+game.BossNames[i])
		}
		v.Box(22, 123, 532, 127, 6, 0x382d49)
		for j := range 23 {
			v.Star(36+j*22, 136+(j*37)%98, 1+(j+v.Tick/45)%3, 0x826698)
		}
		x := 288
		if v.Impact > v.Tick && l.Boss > 0 {
			if !s.Still {
				x += 4 - 8*(v.Tick%2)
			}
			v.Star(348, 191, 8, Gold)
			v.Star(228, 178, 5, Cream)
		}
		v.BossArt(x, 186, i, v.Tick)
		if l.Boss != 0 && i%3 == 0 && l.Seconds(l.Deadline)%4 == 0 {
			v.Center(114, 188, Gold, Bold, "지금 누르면 3배!")
		}
		v.Print(39, 142, Gold, Bold, 1, []string{"4초마다 강타", "후반 타격 2배", "자동 피해 +30%"}[i%3])
		v.Right(537, 142, Cream, Normal, "제한 시간 20초")
		if l.Boss != 0 {
			v.zone(22, 123, 532, 127, "do:bossHit")
			v.meter(49, 230, 477, int(l.BossHP), 100)
			v.button(23, 268, 530, "bossHit", "여기를 연타하거나 스페이스바를 누르세요!", true)
			return fmt.Sprintf("자동 피해 초당 %.1f 이상   ·   제한 시간 안에 게이지를 모두 없애세요.", s.BossDPS())
		}
		label := "도전 시작"
		if !s.BossOpen(i) {
			label = "해당 광산 매출 60%에서 개방"
		}
		if l.Result == -(i + 1) {
			label = "시간 초과  ·  무료 재도전"
		}
		if l.Cleared(i) {
			label = "돌파 완료   ·   보상 수령함"
		}
		v.button(23, 266, 530, "startBoss", label, s.BossOpen(i) && !l.Cleared(i))
		return "돌파 보상   ·   희귀 장비 1개, 알 1개, 부품 10개, 한 삽 +0.5%   ·   지역 이동 후에도 도전 가능"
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
	case "startBoss":
		if s.StartBoss(c.Pick) {
			return "도전 시작!", true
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
