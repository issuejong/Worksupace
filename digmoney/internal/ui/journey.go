package ui

import (
	"fmt"
	"math"
	"strings"

	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

func scaled(amount float64, region int) string {
	if amount <= 0 {
		return "0원"
	}
	n := int(math.Floor(math.Log10(amount))) + region
	if n < 4 {
		return won(int64(math.Round(amount * math.Pow10(region))))
	}
	units := []string{"", "만", "억", "조", "경", "해", "자", "양", "구", "간", "정", "재", "극"}
	if n >= 4*len(units) {
		return fmt.Sprintf("%.1fe%d원", amount*math.Pow10(region-n), n)
	}
	value := amount * math.Pow10(region-4*(n/4))
	decimals := max(0, 2-n%4)
	text := fmt.Sprintf("%.*f", decimals, math.Floor(value*math.Pow10(decimals)+.00000001)/math.Pow10(decimals))
	if decimals > 0 {
		text = strings.TrimRight(strings.TrimRight(text, "0"), ".")
	}
	return text + units[n/4] + "원"
}
func (v *View) money(amount float64) string { return scaled(amount, v.S.Mine.Region) }
func (v *View) hitAge() int {
	age := v.Tick - v.Hit
	if clicks := v.S.Clicks(); clicks > 0 && (!v.S.Done() || v.S.Mine.Active) {
		clicks = min(clicks, 3)
		age = min(age, (v.Tick*clicks%60)/clicks)
	}
	return age
}
func (v *View) clickButton() {
	s := v.S
	price, lock := s.ClickOffer()
	kind := 4
	label := "오토클리커   100m"
	switch {
	case s.Clicker > 0:
		label = fmt.Sprintf("오토   %d회/초", s.Clicker)
		kind = 1
		if s.PausedClick {
			label = "오토   꺼짐"
			kind = 0
		}
		if lock == "" && v.balance() >= price {
			label += "   ↑"
		}
	case lock == "":
		label = "오토클리커   " + v.money(price)
		kind = 2
	}
	v.btn(212, 50, 150, 25, "clicker", label, kind)
}
func (v *View) balance() float64 {
	if v.S.Mine.Active {
		return v.S.Mine.Cash
	}
	return float64(v.S.Money())
}
func (v *View) burstButton() {
	s := v.S
	kind, label := 2, fmt.Sprintf("황금맥 ×%d", s.BoostFactor())
	if s.BoostMS > 0 {
		label = fmt.Sprintf("%d배! %d초", s.BoostFactor(), (s.BoostMS+999)/1000)
		kind = 1
	} else if s.Cooldown > 0 {
		kind = 4
		label = fmt.Sprintf("충전 %d초", (s.Cooldown+999)/1000)
	}
	v.btn(264, 255, 98, 32, "boost", label, kind)
	if s.CanBoost() {
		v.Star(268, 257, 3+v.Tick/18%2, Cream)
	}
}
func (v *View) siteField() {
	s := v.S
	e := &s.Mine
	hit := v.hitAge()
	v.zone(0, 0, Field, Height, "dig")
	v.Site(e.Region, v.Tick, e.Level(true), s.BoostMS > 0)
	shake := 0
	if hit < 6 && !s.Still {
		shake = hit%3 - 1
	}
	tool := 4 + e.Drill%6
	if s.Golden && e.Drill%10 == 0 {
		tool = 10
	}
	v.Dressed(179+shake, 222, tool, s.Golden, v.Tick, hit, s.L.Outfit)
	v.Friend(273, 201, 1+e.Region%9, 2, v.Tick)
	if hit < 25 {
		v.Crystal(228+hit, 195-2*hit, e.Region, 1)
		for k := range 4 {
			v.Rect(213+(k-2)*hit, 218-(k+2)*hit*(24-hit)/19, 4, 4, Jewel(e.Region))
		}
	}
	if v.Tick-v.Hit < 36 && v.Profit > 0 {
		v.Outline(192, 143-(v.Tick-v.Hit)/2, Gold, Ink, Bold, 1, "+"+v.money(v.Profit))
	}
	if v.ToastUntil > v.Tick {
		w := min(356, Measure(Bold, v.Toast)+22)
		v.Panel(187-w/2, 83, w, 34)
		v.Center(187, 94, Ink, Bold, v.Toast)
	}
	if e.CanTravel() {
		v.btn(12, 255, 242, 32, "travel", "광산 인수  ·  "+game.SiteAt(e.Region+1).Name, 1)
	} else {
		v.btn(12, 255, 116, 32, "orders", fmt.Sprintf("납품   %d / 5", e.OrdersDone()), 3)
		v.btn(135, 255, 119, 32, "crew", fmt.Sprintf("훈련권  %d장", e.Tickets()), 0)
	}
	v.burstButton()
	v.clickButton()
	v.stats()
	v.zone(12, 299, 350, 49, "orders")
	v.Frame(12, 299, 350, 49, 0x33253e, 0x84628d, 0x21152f)
	v.Crystal(31, 317, e.Region, 1)
	v.Print(46, 311, Cream, Bold, 1, e.Site().Name)
	n := e.OrdersDone()
	msg := "광산 인수 가능"
	if n < 5 {
		goal := float64(e.Site().Quota) * float64(game.Milestones[n]) / 100
		msg = fmt.Sprintf("%s까지 %s", game.Orders[n], v.money(goal-e.Sales))
	} else if !e.CanTravel() {
		msg = "인수까지 " + v.money(e.Deed()-e.Cash)
	}
	v.Right(348, 313, Gold, Small, msg)
	v.Box(24, 329, 326, 9, 2, 0x21172f)
	w := int(322 * min(1, e.Sales/float64(e.Site().Quota)))
	v.Rect(26, 331, w, 5, 0x52c9a1)
	v.Rect(26, 331, w, 2, 0x9affc4)
	for i, p := range game.Milestones {
		c := 0x806d88
		if i < n {
			c = Gold
		}
		v.Box(24+322*p/100, 328, 5, 11, 1, c)
	}
	v.shop()
}
func (v *View) upgrade(plant bool, y int) {
	e := &v.S.Mine
	lv := e.Level(plant)
	x := 386
	name, action, level, kind := e.Site().Machine, "drill", e.Drill, 2
	kindLabel := "한 삽"
	if plant {
		name, action, level, kind = e.Site().Facility, "plant", e.Plant, 1
		kindLabel = "설비"
	}
	v.Panel(x, y, 179, 119)
	v.Box(x+9, y+9, 51, 52, 4, Ink)
	v.Box(x+11, y+11, 47, 48, 3, 0x453857)
	if plant {
		v.Crystal(x+34, y+31, e.Region, 2)
		v.Rect(x+18, y+47, 33, 5, Gold)
	} else {
		v.Tool(x+33, y+35, 4+level%6, 2)
	}
	v.Print(x+67, y+12, Brown, Small, 1, fmt.Sprintf("%s  Lv.%d", kindLabel, level))
	v.Print(x+67, y+27, Ink, Bold, 1, name)
	v.Print(x+67, y+46, Teal, Small, 1, fmt.Sprintf("지역 강화 %d/10", lv))
	if lv == 10 {
		v.Center(x+90, y+78, Teal, Bold, "지역 강화 완료")
		v.Center(x+90, y+100, Brown, Small, "다음 지역에서 계속 강화")
		return
	}
	price := v.S.UpgradePrice(plant)
	if price > e.Cash {
		action = "lockedMine"
		kind = 0
	}
	label := "강화   " + v.money(price)
	if v.S.L.Batch > 0 && price <= e.Cash {
		label = v.multiLabel(plant)
	}
	v.btn(x+9, y+66, 161, 31, action, label, kind)
	note := fmt.Sprintf("생산량 +%.0f%%", 100*(float64(game.Growth[lv+1])/float64(game.Growth[lv])-1))
	if price > e.Cash {
		note = v.money(price-e.Cash) + " 부족"
	}
	v.Center(x+90, y+102, Brown, Small, note)
}
func (v *View) clickDialog() {
	s := v.S
	v.header("오토클리커")
	v.Tool(288, 109, 5, 3)
	v.Center(288, 146, Ink, Bold, fmt.Sprintf("현재  %d단계  ·  초당 %d회 작동", s.Clicker, s.Clicks()))
	v.Center(288, 171, Brown, Small, "한 삽 수입만큼 자동 채굴해요. 직접 파도 함께 벌어요.")
	note := "동료와 함께 오프라인 수입에도 적용돼요."
	if s.Mine.Region >= 2 {
		note = "내핵 발전소 특전 적용 중   ·   자동 클릭 수입 +15%"
	}
	v.Center(288, 189, Teal, Small, note)
	if s.Clicker > 0 {
		label := "잠시 끄기"
		if s.PausedClick {
			label = "다시 켜기"
		}
		v.btn(157, 211, 262, 33, "toggleClick", label, 3)
	}
	price, lock := s.ClickOffer()
	switch {
	case lock != "":
		v.Center(288, 274, Teal, Bold, lock)
	case v.balance() < price:
		v.Center(288, 262, Ink, Bold, fmt.Sprintf("초당 %d회   ·   %s", s.Clicker+1, v.money(price)))
		v.Center(288, 288, Brown, Normal, v.money(price-v.balance())+" 부족")
	default:
		v.btn(134, 262, 308, 40, "buyClick", fmt.Sprintf("초당 %d회 구매   ·   %s", s.Clicker+1, v.money(price)), 2)
	}
}
func (v *View) route(museum bool) {
	s := v.S
	e := &s.Mine
	title := "지역 지도"
	if museum {
		title = fmt.Sprintf("수집 도감   ·   %d / 24", e.Finds())
	}
	v.header(title)
	for j := range 6 {
		i := v.Page*6 + j
		site := game.Sites[i]
		y := 77 + 31*j
		c := 0xf1dcaf
		if e.Active && i == e.Region {
			c = 0xbce9ad
		}
		v.Box(122, y, 332, 29, 3, c)
		v.Orb(139, y+14, i, 10)
		v.Print(157, y+9, Ink, Normal, 1, site.Name)
		if museum {
			for k := range 2 {
				name := "? ? ?"
				if i*2+k < e.Finds() {
					name = site.Finds[k]
				}
				v.Center(309+k*92, y+10, Teal, Small, name)
			}
		} else {
			state := "미개척"
			if e.Active && e.Region == i {
				state = "채굴 중"
			} else if i < e.Region {
				state = "인수 완료"
			}
			v.Print(276, y+10, Brown, Small, 1, site.Ore)
			if e.Badges&(1<<i) != 0 {
				v.Star(374, y+14, 5, 0xe87f18)
			}
			v.Right(444, y+10, Teal, Small, state)
		}
	}
	note := "청과점에서 대파를 사 오면 맨틀로 출발해요."
	if e.Active {
		note = "인수한 곳마다 +8%  ·  블랙홀 다음은 외곽 성단"
	}
	if museum {
		note = "표본 하나마다 수입 +3%   ·   각 지역 매출 12%, 60%"
	}
	v.Center(288, 269, Brown, Small, note)
	v.btn(125, 285, 150, 29, "flip", fmt.Sprintf("다음 목록   %d / 2", v.Page+1), 0)
	if museum {
		v.btn(283, 285, 168, 29, "book", "분실물 도감", 1)
	} else if e.Active {
		v.btn(283, 285, 168, 29, "orders", "현재 지역 계약", 1)
	} else {
		v.btn(283, 285, 168, 29, "close", "계속 파기", 1)
	}
}
func (v *View) trainDialog() {
	e := &v.S.Mine
	v.header(fmt.Sprintf("동료 훈련   ·   훈련권 %d장", e.Tickets()))
	for i, lv := range e.Training {
		y := 75 + i*25
		v.Friend(136, y+9, i+1, 1, v.Tick)
		v.Print(151, y+5, Ink, Small, 1, game.Crew[i+1])
		v.Print(231, y+5, Teal, Small, 1, []string{"한 삽 +10%", "설비 +15%", "방치 +2%p"}[i%3])
		v.Print(318, y+5, Brown, Small, 1, fmt.Sprintf("Lv.%d", lv))
		if lv < 10 && e.Tickets() > 0 {
			v.btn(367, y-2, 82, 22, fmt.Sprintf("train:%d", i), "훈련", 1)
		} else {
			msg := "훈련권 필요"
			if lv == 10 {
				msg = "최고 단계"
			}
			v.Center(408, y+5, Brown, Small, msg)
		}
	}
	v.Center(288, 304, Brown, Small, "각 납품과 지역 첫 탐사 성공 시 훈련권을 한 장 받아요.")
}
func (v *View) contracts() {
	e := &v.S.Mine
	v.header(e.Site().Name + "   ·   " + e.Site().Ore)
	v.row(81, "누적 매출", v.money(e.Sales)+" / "+v.money(float64(e.Site().Quota)))
	for i, p := range game.Milestones {
		y := 107 + i*25
		label := game.Orders[i]
		if i%2 == 1 && e.Region < len(game.Sites) {
			label += "   ·   " + e.Site().Finds[i/2]
		}
		v.Print(134, y, Brown, Normal, 1, fmt.Sprintf("%d%%", p))
		v.Print(186, y, Ink, Normal, 1, label)
		status := "훈련권 +1"
		if i < e.OrdersDone() {
			status = "완료"
		}
		v.Right(442, y, Teal, Normal, status)
	}
	v.Center(288, 238, Teal, Small, "인수 특전   ·   "+e.Perk())
	if e.CanTravel() {
		v.btn(137, 268, 302, 36, "travel", "인수하기   "+v.money(e.Deed()), 1)
	} else {
		v.btn(137, 268, 302, 36, "close", "인수 비용   "+v.money(e.Deed()), 0)
	}
}
func (v *View) travelDialog() {
	e := &v.S.Mine
	v.header("광산 인수")
	v.Orb(288, 111, e.Region+1, 31)
	v.Center(288, 156, Ink, Bold, e.Site().Name+"   →   "+game.SiteAt(e.Region+1).Name)
	v.row(189, "인수 비용", v.money(e.Deed()))
	v.row(212, "남는 돈", v.money(e.Cash-e.Deed()))
	v.Center(288, 234, Teal, Small, e.Perk())
	v.Center(288, 250, Brown, Small, "수입 보너스 +8%  ·  남은 강화도 모두 완료")
	v.btn(130, 270, 103, 35, "close", "취소", 0)
	v.btn(244, 270, 202, 35, "travelNow", "인수하고 출발", 1)
}
func (v *View) prospect() {
	e := &v.S.Mine
	p := e.Survey
	v.header("광맥 탐사   ·   " + e.Site().Ore)
	for i := range 16 {
		x, y := 126+41*(i%4), 83+41*(i/4)
		if p.Probes&(1<<i) != 0 || p.Over() && p.Target == 1+i {
			v.Box(x, y, 38, 38, 4, Ink)
			if d := p.Distance(i); d == 0 {
				v.Crystal(x+18, y+19, e.Region, 2)
			} else {
				v.Center(x+19, y+13, Gold, Bold, fmt.Sprint(d))
			}
		} else if !p.Over() {
			v.btn(x, y, 38, 36, fmt.Sprintf("probe:%d", i), "?", 3)
		} else {
			v.Box(x, y, 38, 38, 4, 0xdab786)
		}
	}
	v.Center(375, 95, Ink, Bold, fmt.Sprintf("시추 %d / 4", game.Count(p.Probes)))
	v.Center(375, 125, Brown, Small, "네 번 안에 광석을 찾아요.")
	v.Center(375, 146, Brown, Small, "숫자는 광석까지 남은")
	v.Center(375, 163, Brown, Small, "가로 + 세로 칸 수예요.")
	v.Center(375, 197, Teal, Small, fmt.Sprintf("자동 수입 %d초 보상", e.SurveySeconds()))
	v.Center(375, 214, Teal, Small, "최대 지역 목표의 8%")
	if p.Over() {
		result := "아깝다! 광석 위치를 확인해 보세요."
		if p.Won() {
			result = "발굴 성공!   +" + v.money(p.Prize)
		}
		v.Center(288, 254, Teal, Bold, result)
		if p.Wait > 0 {
			v.btn(161, 277, 254, 31, "close", fmt.Sprintf("%d초 후 재탐사  ·  닫기", (p.Wait+999)/1000), 0)
		} else {
			v.btn(161, 277, 254, 31, "rescan", "다시 탐사", 1)
		}
	} else {
		note := "첫 성공 시 추가 훈련권 한 장!"
		if e.Region >= len(game.Sites) || e.Badges&(1<<e.Region) != 0 {
			note = "성공하면 매출과 잔액이 함께 올라요."
		}
		v.Center(288, 265, Teal, Normal, note)
		v.Center(288, 292, Brown, Small, "창을 닫아도 단서와 남은 기회가 유지돼요.")
	}
}
