package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

func (v *View) teamPanel() string {
	s := v.S
	l := &s.L
	i := v.Pick
	switch v.Tab {
	case staff:
		for j := range 9 {
			x, y := 20+70*(j%3), 86+59*(j/3)
			k := 4
			if s.Recruited(j) {
				k = 3
			}
			if i == j {
				k = 1
			}
			v.btn(x, y, 65, 54, id("pick", j), "", k)
			v.Friend(x+32, y+20, j+1, 1, v.Tick)
			label := "미고용"
			if s.Recruited(j) {
				label = "진화 " + num(l.Jobs[j])
			}
			if l.Trip > 0 && l.Traveler == j {
				label = "파견 중"
			}
			v.Center(x+32, y+36, []int{Ink, Ink, Ink, Ink, Cream}[k], Small, label)
		}
		label := "최종 직업"
		if l.Jobs[i] < 2 {
			label = game.Careers[i][l.Jobs[i]] + "  ·  부품 " + num(6+l.Jobs[i]*18)
		}
		v.button(20, 277, 206, "evolve", label, s.Recruited(i) && l.Jobs[i] < 2)
		v.Print(241, 93, Ink, Bold, 1, l.Job(i))
		v.Right(550, 94, Teal, Small, fmt.Sprintf("진화마다 생산 +1%% · 파견 시간 -10%%"))
		r := game.Routes[v.Option]
		v.arrow(242, 119, 307, r.Name)
		v.Center(396, 164, Brown, Normal, fmt.Sprintf("기본 %d분   ·   부품 %d   먹이 %d   알 %d", r.Minutes, r.Parts, r.Food, r.Eggs))
		v.Box(241, 189, 310, 76, 5, Ink)
		if l.Trip == 0 {
			v.Center(396, 204, Gold, Bold, "파견 대기 중")
			v.Center(396, 233, Cream, Normal, "게임을 꺼도 파견은 계속돼요.")
			v.button(241, 277, 310, "dispatch", "이 동료 보내기", s.Recruited(i))
		} else {
			v.Center(396, 204, Gold, Bold, l.Job(l.Traveler)+"  ·  "+game.Routes[l.Trip-1].Name)
			v.Center(396, 231, Cream, Bold, "귀환까지  "+clockText(l.Seconds(l.Arrive)))
			v.button(241, 277, 310, "trip", "귀환 보상 받기", l.Arrive <= l.Now)
		}
		return "동료를 고르고 화살표로 파견지를 정하세요. 파견 중에도 기존 자동 수입은 유지돼요."
	case pets, forge:
		pet := v.Tab == pets
		for j := range 6 {
			x, y := 20+j%2*116, 87+j/2*75
			k := 3
			if i == j {
				k = 1
			}
			v.btn(x, y, 111, 70, id("pick", j), "", k)
			name := game.GearNames[j]
			if pet {
				name = game.Animals[j]
				v.Pet(x+54, y+27, j, 1, v.Tick)
			} else {
				v.Tool(x+56, y+25, []int{10, 3, 4, 6, 0, 8}[j], 2)
			}
			if pet && l.Pet == j+1 || !pet && l.Equipped == j+1 {
				v.Star(x+94, y+12, 6, Cream)
			}
			v.Center(x+54, y+49, Ink, Bold, name)
		}
		if pet {
			lv := l.Pets[i]
			pow := 1 + max(0, lv-1)/5
			v.Box(260, 87, 294, 111, 6, Ink)
			v.Pet(318, 144, i, pow, v.Tick)
			v.Print(376, 110, Gold, Bold, 1, game.Animals[i]+"  Lv."+num(lv))
			v.Print(376, 137, Cream, Normal, 1, game.PetTraits[i])
			v.Print(376, 165, 0x83e7be, Small, 1, "진화 단계  "+num(pow)+" / 3")
			if lv > 0 {
				v.button(262, 208, 142, "pet", "함께 채굴", l.Pet != i+1)
				v.button(410, 208, 142, "feed", "먹이 주기", l.Food > 0)
			} else {
				v.button(262, 208, 290, "egg", "알 1개 부화 시작   ·   "+num(i+1)+"분", l.Incubating == 0 && l.Eggs > 0)
			}
			if l.Incubating > 0 {
				v.button(262, 260, 290, "hatch", game.Animals[l.Incubating-1]+" 꺼내기   "+clockText(l.Seconds(l.HatchAt)), l.Now >= l.HatchAt)
			} else {
				if i == 1 {
					v.Center(405, 270, Brown, Normal, fmt.Sprintf("분실물 %d건 발견 · 건당 부품 +2와 답례금", l.RecoveredGoods))
				} else {
					v.Center(405, 270, Brown, Normal, "한 번에 한 마리만 데려갈 수 있어요.")
				}
			}
			return "출석하거나 사건을 해결해 알을 모으세요. Lv.6과 Lv.11에 진화하면 효과가 2배, 3배가 돼요."
		}
		grade := l.Grade(i)
		name := "미보유"
		if grade >= 0 {
			name = game.Rarity[grade]
		}
		v.Center(406, 97, Ink, Bold, name+"   ·   "+game.GearNames[i])
		v.Center(406, 122, Teal, Normal, game.Traits[i])
		for j, n := range l.Gear[i] {
			x, y := 262+(j%3)*98, 147+(j/3)*36
			v.Box(x, y, 93, 32, 4, Ink)
			v.Center(x+46, y+10, []int{Cream, 0x97eb9d, 0x7bcdff, 0xeb99ff, Gold, 0xff9990}[j], Normal, game.Rarity[j]+" "+num(n))
		}
		v.button(262, 230, 144, "craft", "제작  ·  부품 2", l.Parts >= 2)
		v.btn(411, 230, 141, 32, "do:fuse", "중복 합성", 3)
		v.button(262, 276, 290, "equip", "최고 등급 장착", grade >= 0)
		return "같은 등급 2개를 상위 1개로 합성해요. 장착한 종류는 가장 높은 등급이 적용돼요."
	}
	return ""
}
func (c *Controller) teamAct(a string) (string, bool) {
	s := c.S
	l := &s.L
	i := c.Pick
	switch a {
	case "evolve":
		if s.Evolve(i) {
			return l.Job(i) + " 진화 완료!", true
		}
		return "미고용, 파견 중, 부품 부족 또는 최고 단계예요.", false
	case "dispatch":
		if s.Send(i, c.Option) {
			return l.Job(i) + " 출발!", true
		}
	case "trip":
		if s.CollectTrip() {
			return "파견 완료! 수입과 보급품을 받았어요.", true
		}
	case "egg":
		if l.Incubate(i) {
			return "알이 조금씩 움직여요.", true
		}
	case "hatch":
		if l.Hatch() {
			return game.Animals[l.Pet-1] + " 부화! 함께 채굴해요.", true
		}
	case "pet":
		if l.Pets[i] > 0 {
			l.Pet = i + 1
			return "동행  ·  " + game.Animals[i], true
		}
	case "feed":
		before := l.Pets[i]
		if l.Feed(i) {
			if before == 11 {
				return "다 자란 펫이 부품 1개를 가져왔어요!", true
			}
			if l.Pets[i]%5 == 1 {
				return "진화 성공! 펫 효과가 강해졌어요.", true
			}
			return "펫이 자랐어요!", true
		}
	case "craft":
		if l.Craft(i) {
			return game.GearNames[i] + " 제작 완료", true
		}
	case "fuse":
		if n := l.Fuse(i); n > 0 {
			return "등급 합성 " + num(n) + "회 완료!", true
		}
		return "같은 등급 장비가 2개 이상 필요해요.", false
	case "equip":
		if l.Grade(i) >= 0 {
			l.Equipped = i + 1
			return game.GearNames[i] + " 장착!", true
		}
	}
	return "보유 수량과 남은 시간을 확인해 주세요.", false
}
