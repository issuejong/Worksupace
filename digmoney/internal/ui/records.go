package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

var quantities = [...]string{"×1", "×10", "MAX"}

func (v *View) recordPanel() string {
	s := v.S
	l := &s.L
	switch v.Tab {
	case daily:
		v.Box(20, 87, 535, 60, 4, Ink)
		v.Print(33, 98, Gold, Bold, 1, "누적 출석   "+num(l.Total[game.Attends])+"일")
		v.Print(33, 121, Cream, Small, 1, "매일 부품 5개, 먹이 3개, 알 1개   ·   7일과 30일마다 추가 보급")
		label := "출석하기"
		if l.Day <= l.CheckDay {
			label = "출석 완료"
		} else if l.BonusDay() > 0 {
			label = "특별 출석!"
		}
		v.button(412, 102, 130, "checkin", label, l.CheckDay < l.Day)
		for j := range 3 {
			q := game.Tasks[l.Task(j)]
			y := 163 + j*50
			v.Print(28, y+10, Ink, Bold, 1, q.Name)
			v.meter(198, y+11, 122, l.Today[q.Topic], q.Goal)
			v.Right(391, y+11, Teal, Small, fmt.Sprintf("%d / %d", min(l.Today[q.Topic], q.Goal), q.Goal))
			label := "보상 받기"
			if l.Daily&(1<<j) != 0 {
				label = "수령 완료"
			}
			v.button(412, y, 130, "task"+num(j), label, l.TaskReady(j))
		}
		return "한국 시간 자정 갱신   ·   미션마다 부품 4개와 먹이 2개   ·   전부 달성하면 알 1개와 부품 8개"
	case awards:
		v.arrow(25, 84, 526, fmt.Sprintf("달성 %d / %d    ·    %d / 3쪽", s.Stars(), game.Topics*10, v.Pick+1))
		for j := range 7 {
			i := v.Pick*7 + j
			g := game.Goals[i]
			r := s.Rank(i)
			y := 122 + j*27
			v.Print(28, y+4, Brown, Bold, 1, g.Name)
			for k := range 10 {
				x := 165 + 22*k
				c := 0xd3b17f
				if k < r {
					c = Teal
				}
				v.Box(x, y+1, 19, 18, 4, c)
				if k < r {
					v.Star(x+9, y+10, 6, Gold)
				} else {
					v.Center(x+9, y+5, Cream, Small, num(k+1))
				}
			}
			msg := "완료"
			if r < 10 {
				msg = fmt.Sprintf("%s / %s", comma(int64(s.Progress(i))), comma(int64(g.Values[r])))
			}
			v.Right(545, y+4, Teal, Bold, msg)
		}
		return "각 업적은 10단계입니다. 달성한 별의 개수로 새 칭호와 왕관을 열어요."
	case wardrobe:
		v.Box(19, 88, 181, 220, 5, Ink)
		v.Center(108, 112, Gold, Bold, game.Titles[l.Title])
		v.Dressed(106, 229, s.Tool, s.Golden, v.Tick, 60, l.Outfit)
		v.Center(106, 253, Cream, Bold, game.Outfits[l.Outfit])
		v.Center(106, 279, Gold, Small, fmt.Sprintf("업적 %d / 210", s.Stars()))
		for j, name := range game.Outfits {
			k := 3
			if l.Outfit == j {
				k = 1
			}
			if !s.Wardrobe(j) {
				k = 4
			}
			v.btn(211+j%2*174, 88+j/2*49, 168, 44, "do:dress"+num(j), name+"  "+[]string{"기본", "원룸", "업적 50", "달 도착"}[j], k)
		}
		v.arrow(212, 199, 339, game.Titles[v.Pick])
		v.button(212, 248, 339, "title", fmt.Sprintf("칭호 달기    ·    업적 %d개 필요", game.TitleAt[v.Pick]), s.Stars() >= game.TitleAt[v.Pick])
		return "옷과 칭호는 채굴 화면에 표시됩니다. 원하는 조합으로 바꿔 보세요."
	case assets:
		v.Box(20, 88, 534, 61, 5, Ink)
		v.Print(36, 110, Cream, Bold, 1, "순자산")
		v.Print(117, 105, Gold, Bold, 2, v.money(s.Worth()))
		_, auto := s.RatesNow()
		sold := 0.
		for j := range game.Estate {
			sold += s.Value(j)
		}
		stock := 0.
		for j, n := range l.Ore {
			stock += float64(n) * s.Quote(j)
		}
		for j, p := range [][2]string{{"현금", v.money(s.Cash())}, {"건물 시세", v.money(sold)}, {"창고 평가액", v.money(stock)}, {"우리 집", game.Houses[l.House].Name}, {"누적 수입", v.money(s.Income())}, {"최고 초당 수입", v.money(l.Peak)}, {"현재 자동 수입", v.money(auto)}, {"수동 채굴", comma(int64(l.Total[game.Taps])) + "회"}} {
			x, y := 29+j%2*266, 166+j/2*38
			v.Print(x, y, Brown, Normal, 1, p[0])
			v.Right(x+239, y, Teal, Bold, p[1])
			v.Rect(x, y+20, 240, 1, 0xe4be88)
		}
		return "순자산은 현금, 건물, 창고, 집과 선물을 합산합니다. 기록은 이번 확장판부터 집계해요."
	case automate:
		v.Center(288, 96, Ink, Bold, "구매 수량    ·    도구와 동료, 광산 장비와 설비에 적용")
		for j, label := range quantities {
			k := 3
			if l.Batch == j {
				k = 1
			}
			v.btn(21+j*180, 119, 174, 36, "do:quantity"+num(j), label, k)
		}
		v.Center(288, 174, Ink, Bold, "자동 강화    ·    지하 100m 이후")
		for j, label := range game.AutoModes {
			k := 3
			if l.Auto == j {
				k = 1
			}
			v.btn(21+j*135, 196, 129, 34, "do:auto"+num(j), label, k)
		}
		v.Center(288, 249, Brown, Normal, "우선순위에 맞춰 살 수 있는 단계를 구매해요. 마지막 납품 뒤에는 인수금을 모아요.")
		v.Center(288, 281, Teal, Bold, "설정을 바꾸면 바로 적용됩니다. 오토클리커는 직접 구매하세요.")
		return "MAX는 현재 잔액으로 살 수 있는 만큼 구매합니다. 미니 창에서도 자동 강화는 계속돼요."
	}
	return ""
}
func (c *Controller) recordAct(a string) (string, bool) {
	s := c.S
	l := &s.L
	switch a {
	case "checkin":
		if l.CheckIn() {
			return "출석 선물 도착! 동료 메뉴에서 펫을 부화시켜 보세요.", true
		}
	case "title":
		if s.Stars() >= game.TitleAt[c.Pick] {
			l.Title = c.Pick
			return "칭호를 바꿨어요.", true
		}
	default:
		for i := range 4 {
			if a == "auto"+num(i) {
				l.Auto = i
				return "자동 강화  ·  " + game.AutoModes[i], true
			}
			if a == "quantity"+num(i) && i < 3 {
				l.Batch = i
				return "수량  ·  " + quantities[i], true
			}
			if a == "dress"+num(i) && s.Wardrobe(i) {
				l.Outfit = i
				return game.Outfits[i] + " 착용!", true
			}
			if a == "task"+num(i) && l.Redeem(i) {
				return "미션 보상 지급 완료!", true
			}
		}
	}
	return "이미 받았거나 아직 조건을 달성하지 못했어요.", false
}
