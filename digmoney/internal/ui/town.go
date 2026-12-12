package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

func (v *View) townPanel() string {
	s := v.S
	l := &s.L
	i := v.Pick
	switch v.Tab {
	case town:
		v.Skyline(v.Tick, l.Buildings, i)
		for j := range game.Estate {
			v.zone(21+59*j, 87, 58, 106, id("pick", j))
		}
		a := game.Estate[i]
		v.arrow(21, 214, 254, fmt.Sprintf("%d. %s", i+1, a.Name))
		v.Print(292, 223, Teal, Bold, 1, fmt.Sprintf("소유 Lv.%d   ·   전체 임대료 +%.1f%%", l.Buildings[i], l.Rent()))
		cost := s.EstateCost(i)
		label := "인수  " + scaled(a.Price, 0)
		if l.Buildings[i] != 0 {
			label = "리모델링  " + v.money(cost)
		}
		if l.Buildings[i] == 3 {
			label = "최고 등급"
		}
		v.button(20, 253, 253, "invest", label, s.Budget() >= cost && l.Buildings[i] < 3)
		label = "매각  " + v.money(s.Value(i))
		if v.Confirm {
			label = "한 번 더 눌러 매각"
		}
		v.button(285, 253, 270, "sellProperty", label, l.Buildings[i] > 0)
		v.Center(288, 297, Brown, Normal, fmt.Sprintf("리모델링은 2회까지   ·   임대료는 자동 수입에 합산   ·   지출 가능 %s", v.money(s.Budget())))
		return "건물을 직접 선택하세요. 보유 시간과 시세에 따라 매각 가격이 달라져요."
	case house:
		v.HouseScene(l.House, l.Placed)
		v.Box(25, 89, 135, 22, 3, Ink)
		v.Center(93, 95, Cream, Small, "우리 집   "+game.Houses[l.House].Name)
		for j := range 4 {
			v.zone(23+j*132, 117, 129, 84, id("opt", j))
		}
		v.Box(28+132*v.Option, 191, 115, 5, 2, Gold)
		label := "개인 행성 완성!"
		if l.House < 9 {
			a := game.Houses[l.House+1]
			label = a.Name + " 이사  " + scaled(a.Price, 0)
		}
		v.button(20, 210, 253, "move", label, l.House < 9 && s.Budget() >= s.Local(game.Houses[l.House+1].Price))
		v.Center(413, 221, Brown, Normal, "엄마  “"+game.Mom[l.Reaction]+"”")
		for j, a := range game.Gifts {
			v.pick(20+135*j, 249, 130, 28, j, a.Name)
		}
		label = "선물하기   " + scaled(game.Gifts[i].Price, 0)
		if l.Placed[i] > 0 {
			label = "선택한 자리로 옮기기"
		}
		v.button(294, 282, 260, "gift", label, true)
		v.Center(151, 293, Teal, Bold, fmt.Sprintf("%d번 자리에 배치   ·   한 삽 +1%%", v.Option+1))
		return "방 안을 눌러 자리를 고르세요. 이미 선물한 물건끼리는 위치를 바꿀 수 있어요."
	case exchange:
		v.Print(23, 91, Brown, Bold, 1, fmt.Sprintf("속보  %s!  %s 230%%", game.News[l.Hot()], game.Minerals[l.Hot()]))
		v.Right(551, 92, Teal, Normal, fmt.Sprintf("시세 변동까지 %d초", 180-l.Now/1000%180))
		for j, n := range game.Minerals {
			x, y := 21+j%2*270, 113+j/2*41
			v.Box(x, y, 261, 38, 4, Ink)
			v.Crystal(x+16, y+19, j, 1)
			v.Print(x+32, y+6, Cream, Bold, 1, n+"  "+num(l.Ore[j])+"개")
			v.Print(x+32, y+22, Gold, Small, 1, fmt.Sprintf("%d%%  %s", l.PricePct(j), v.money(s.Quote(j))))
			k := 4
			if l.Ore[j] > 0 {
				k = 1
			}
			v.btn(x+186, y+4, 70, 30, "do:ore"+num(j), "전량 판매", k)
		}
		v.Print(24, 253, Ink, Bold, 1, fmt.Sprintf("창고  %d / %d", l.Stock(), l.Capacity()))
		v.meter(144, 254, 103, l.Stock(), l.Capacity())
		label := "창고 +30   부품 " + num(3+l.Storage*2)
		if l.Storage == 8 {
			label = "창고 최대 확장"
		}
		v.button(290, 244, 261, "storage", label, l.Storage < 8 && l.Parts >= 3+l.Storage*2)
		v.btn(22, 282, 260, 31, "do:autoSell", "자동 판매   "+game.SellModes[l.AutoSell], 3)
		v.Center(419, 291, Brown, Normal, "시세는 3분마다 바뀌어요.")
		return "20m부터 20초마다 채집합니다. 창고가 꽉 차면 남는 광물은 확률에 따라 부품이 돼요."
	}
	return ""
}
func (c *Controller) townAct(a string) (string, bool) {
	s := c.S
	l := &s.L
	i := c.Pick
	switch a {
	case "invest":
		if s.Invest(i) {
			return game.Estate[i].Name + " Lv." + num(l.Buildings[i]) + " · 임대료가 늘었어요!", true
		}
	case "sellProperty":
		if l.Buildings[i] == 0 {
			return "보유한 건물만 팔 수 있어요.", false
		}
		if !c.Confirm {
			c.Confirm = true
			return "매각하면 이 건물의 임대료도 사라져요.", false
		}
		c.Confirm = false
		n := s.Value(i)
		if s.SellProperty(i) {
			return "매각 완료  +" + c.money(n), true
		}
	case "move":
		if s.Move() {
			return game.Houses[l.House].Name + " 입주 완료! 한 삽 +1%", true
		}
	case "gift":
		if s.Decorate(i, c.Option+1) {
			return game.Gifts[i].Name + " 배치 완료!", true
		}
		return "빈자리와 지출 가능 금액을 확인하세요.   " + c.money(s.Budget()), false
	case "storage":
		if s.Expand() {
			return "창고 30칸 추가!", true
		}
		return "부품이나 창고 한도를 확인하세요.", false
	case "autoSell":
		l.AutoSell = (l.AutoSell + 1) % 4
		s.Liquidate()
		return "자동 판매  ·  " + game.SellModes[l.AutoSell], true
	default:
		for j := range game.Minerals {
			if a == "ore"+num(j) {
				n := float64(l.Ore[j]) * s.Quote(j)
				if s.SellOre(j) {
					return "판매 완료  +" + c.money(n), true
				}
				return "보유한 광물이 없어요.", false
			}
		}
	}
	if !s.Mine.Active {
		return "대파와 필수 강화 비용을 남겨 둬요. 지금 쓸 수 있는 돈은 " + c.money(s.Budget()) + "입니다.", false
	}
	return "잔액과 최고 등급을 확인하세요.", false
}
