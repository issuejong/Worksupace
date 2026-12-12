package game

import (
	"fmt"
	"math"
)

// A mine pays ten times as much as the previous one. Keep accounts in
// units of 10^Region won, including carried funds, so even the endless
// frontier never needs gigantic floating point exponents.
type Expedition struct {
	Survey       Survey
	Badges       uint16
	Active       bool
	Region       int
	Cash, Sales  float64
	Drill, Plant int
	Training     [9]int
	Recovered    uint16
	Elapsed      int64
}

type Site struct {
	Name, Ore, Machine, Facility, Story string
	Finds                               [2]string
	Quota                               int64
}

var Sites = [...]Site{
	{"맨틀 사우나", "불씨석", "용암 국자", "지열 펌프", "사장님, 여기선 계란이 3초 만에 익어요.", [2]string{"안 녹는 얼음", "반숙 운석"}, 650_000_000},
	{"내핵 발전소", "핵철", "자석 곡괭이", "회전 발전기", "지구가 도는 김에 전기 좀 쓸게요.", [2]string{"지구의 태엽", "거꾸로 나침반"}, 1_700_000_000},
	{"달 토끼 농장", "달빛 쌀", "절구 드릴", "떡 방앗간", "토끼가 파전 재료도 납품해 달래요.", [2]string{"토끼 발자국", "보름달 떡"}, 4_000_000_000},
	{"화성 온실", "붉은 모래", "분화구 삽", "모래 온실", "대파 한 뿌리로 화성을 초록색으로!", [2]string{"화성 감자", "우주 물뿌리개"}, 9_800_000_000},
	{"소행성 시장", "별조각", "운석 집게", "무중력 장터", "거스름돈이 자꾸 우주로 날아가요.", [2]string{"꼬리별 동전", "혜성 영수증"}, 20_000_000_000},
	{"목성 폭풍항", "번개석", "벼락 흡입기", "구름 조선소", "오늘도 배송 지연. 비바람이 300년째래요.", [2]string{"병 속의 번개", "폭풍 나비"}, 43_000_000_000},
	{"토성 고리역", "고리 얼음", "궤도 톱", "고리 순환선", "다음 역은 방금 지나온 그 역입니다.", [2]string{"토성 반지", "무한 정기권"}, 82_000_000_000},
	{"해왕성 빙하", "푸른 결정", "빙하 송곳", "심해 잠수정", "바다 밑에서 별이 자라고 있어요.", [2]string{"빙하 고래알", "파란 소라"}, 145_000_000_000},
	{"혜성 우체국", "혜성 가루", "꼬리 빗자루", "성간 우체국", "아빠가 보낸 편지가 나보다 먼저 왔다!", [2]string{"천 년짜리 우표", "아빠의 엽서"}, 255_000_000_000},
	{"태양 제련소", "태양 금", "흑점 압축기", "태양 용광로", "선크림을 발랐더니 금이 됐어요.", [2]string{"금빛 흑점", "불사조 깃털"}, 440_000_000_000},
	{"은하수 목장", "성운 우유", "성운 거품기", "별빛 목장", "이 우유 한 잔에 은하가 통째로!", [2]string{"별빛 치즈", "외계인 방울"}, 740_000_000_000},
	{"블랙홀 식당", "암흑 소금", "중력 스푼", "시공간 주방", "주문하신 대파국, 어제 배달해 드릴게요.", [2]string{"멈춘 손목시계", "엄마의 국자"}, 1_200_000_000_000},
}
var Milestones = [...]int{3, 12, 30, 60, 100}
var Orders = [...]string{"첫 납품", "표본 채취", "대량 수출", "희귀 표본", "독점 계약"}
var Growth = [...]int{100, 126, 158, 200, 251, 316, 398, 501, 631, 794, 1000}
var costs = [...]int{2, 3, 5, 8, 12, 18, 26, 39, 56, 81}

const MaxClick = 9

var clickDepth = [...]int64{100, 250, 500}
var clickPrice = [...]int64{30000, 300000, 2000000}
var clickSite = [...]int{0, 1, 3, 5, 7, 10}

func SiteAt(i int) Site {
	if i < len(Sites) {
		return Sites[i]
	}
	// Each later galaxy has a different order of terrain and contracts.
	s := Sites[(i*7+3)%len(Sites)]
	s.Name = fmt.Sprintf("외곽 성단 %d", i-len(Sites)+1)
	s.Story = "새 우편번호를 받았어요. 여기도 배달 가능!"
	s.Quota = Sites[len(Sites)-1].Quota + int64(i-len(Sites)+1)*150_000_000_000
	return s
}
func (e *Expedition) Site() Site { return SiteAt(e.Region) }
func (e *Expedition) OrdersDone() int {
	if !e.Active {
		return 0
	}
	for n, p := range Milestones {
		if e.Sales < float64(e.Site().Quota)*float64(p)/100 {
			return n
		}
	}
	return len(Milestones)
}
func (e *Expedition) Finds() int {
	n := e.OrdersDone()
	return min(len(Sites)*2, e.Region*2+n/2)
}
func (e *Expedition) Deed() float64   { return float64(e.Site().Quota) * .42 }
func (e *Expedition) CanTravel() bool { return e.Active && e.OrdersDone() == 5 && e.Cash >= e.Deed() }
func (e *Expedition) Travel() bool {
	if !e.CanTravel() || e.Region >= 1000000 {
		return false
	}
	e.Cash = (e.Cash - e.Deed()) / 10
	e.Sales = 0
	e.Region++
	e.Survey = Survey{}
	// Acquisition includes installation of any remaining upgrades at that mine.
	e.Drill = e.Region * 10
	e.Plant = e.Region * 10
	return true
}
func (s *State) Depart() bool {
	if !s.Home || s.Mine.Active {
		return false
	}
	s.L.Past = s.Income()
	s.Mine = Expedition{Active: true, Cash: float64(s.Money())}
	return true
}
func (e *Expedition) Level(plant bool) int {
	if plant {
		return e.Plant - e.Region*10
	}
	return e.Drill - e.Region*10
}
func (e *Expedition) Price(plant bool) float64 {
	lv := e.Level(plant)
	if lv == 10 {
		return 0
	}
	cost := float64(e.Site().Quota) * float64(costs[lv]) / 1000
	if e.Region >= 5 {
		cost *= .90
	}
	return cost
}
func (e *Expedition) Upgrade(plant bool) bool {
	return e.buyUpgrade(plant, e.Price(plant))
}
func (e *Expedition) buyUpgrade(plant bool, price float64) bool {
	if !e.Active || price <= 0 || e.Cash < price {
		return false
	}
	e.Cash -= price
	if plant {
		e.Plant++
	} else {
		e.Drill++
	}
	return true
}
func (e *Expedition) Tickets() int {
	if !e.Active {
		return 0
	}
	count := e.Region*5 + e.OrdersDone() + 3 + Count(e.Badges)
	if e.Region >= 4 {
		count += 3
	}
	if e.Region >= 12 {
		count += 5
	}
	for _, lv := range e.Training {
		count -= lv
	}
	return count
}
func (e *Expedition) Skill(group int) int {
	sum := 0
	for i := group; i < len(e.Training); i += 3 {
		sum += e.Training[i]
	}
	return sum
}
func (e *Expedition) Train(i int) bool {
	if i < 0 || i >= len(e.Training) || e.Training[i] >= 10 || e.Tickets() <= 0 {
		return false
	}
	e.Training[i]++
	return true
}

func (s *State) Clicks() int {
	if s.PausedClick {
		return 0
	}
	return s.Clicker
}

// The first three levels are always affordable before buying the leek,
// even if the player has bought every tool and returned every item.
func (s *State) ClickOffer() (float64, string) {
	if s.Clicker >= MaxClick {
		return 0, "최고 단계"
	}
	if s.Clicker < 3 && !s.Mine.Active {
		if s.Done() {
			return 0, "다음 지역에서 구매 가능"
		}
		if s.Work < At(clickDepth[s.Clicker]) {
			return 0, fmt.Sprintf("%dm에서 해금", clickDepth[s.Clicker])
		}
		return float64(clickPrice[s.Clicker]), ""
	}
	if s.Clicker < 3 {
		return float64(clickPrice[s.Clicker]) / math.Pow10(min(s.Mine.Region, 15)), ""
	}
	i := clickSite[s.Clicker-3]
	if !s.Mine.Active || s.Mine.Region < i {
		return 0, Sites[i].Name + "에서 해금"
	}
	return float64(s.Mine.Site().Quota) * .025, ""
}
func (s *State) BuyClick() bool {
	cost, lock := s.ClickOffer()
	if lock != "" || cost <= 0 {
		return false
	}
	if !s.Mine.Active {
		if s.Money() < int64(cost) {
			return false
		}
		s.Spent += int64(cost)
		s.PaidClicks++
	} else {
		if s.Mine.Cash < cost {
			return false
		}
		s.Mine.Cash -= cost
	}
	s.Clicker++
	s.PausedClick = false
	return true
}
func (s *State) AutoPower() int64 { return Auto[s.Helpers] + Power[s.Tool]*int64(s.Clicks()) }
func (s *State) CanBoost() bool {
	return s.Work >= At(20) && (s.Mine.Active || !s.Done()) && s.Cooldown == 0
}
func (s *State) Boost() bool {
	if !s.CanBoost() {
		return false
	}
	s.BoostMS = 1000 * s.BoostSeconds()
	s.Cooldown = 60000
	if s.Mine.Region >= 6 {
		s.Cooldown = 45000
	}
	s.Cooldown -= int64(s.L.GearPower(4)) * 2000
	return true
}
func (s *State) Burst() int64 {
	if s.BoostMS > 0 {
		return s.BoostFactor()
	}
	return 1
}
func (s *State) BaseMult() float64 {
	e := &s.Mine
	return s.Mult() * (1 + float64(e.Region)*.08 + float64(e.Finds())*.03)
}

// Additional regional facilities are cumulative across each journey.
func (s *State) Rates() (tap, auto float64) {
	e := &s.Mine
	m := s.BaseMult()
	tap = 300 * float64(Growth[e.Level(false)]) * (1 + .10*float64(e.Skill(0)) + .12*float64(e.Region/2)) * m
	plant := 600 * float64(Growth[e.Level(true)]) * (1 + .15*float64(e.Skill(1)) + .2*float64((e.Region+1)/2)) * m
	if e.Region >= 11 {
		tap *= 1.15
	}
	tap *= s.Hand()
	click := tap * float64(s.Clicks())
	if e.Region >= 2 {
		click *= 1.15
	}
	return tap, (plant + click) * s.Idle() * (1 + s.L.Rent()/100)
}
func (s *State) collect(sum float64) {
	s.Mine.Cash += sum
	s.Mine.Sales += sum
}

// Split long stretches at order thresholds so the very next millisecond
// earns the bonus from a newly discovered specimen, including offline.
func (s *State) produce(ms int64, factor float64) {
	e := &s.Mine
	for ms > 0 {
		_, auto := s.Rates()
		rate := auto * factor / 1000
		step := ms
		if n := e.OrdersDone(); n < len(Milestones) {
			left := float64(e.Site().Quota)*float64(Milestones[n])/100 - e.Sales
			step = min(step, max(1, int64(math.Ceil(left/rate))))
		}
		s.collect(float64(step) * rate)
		ms -= step
	}
}

// Buy back a discovery sold on the first trip. All ten bonuses remain
// attainable without ever restarting the original run.
func (s *State) Recover(i int) bool {
	if !s.Mine.Active || i < 0 || i >= len(Items) {
		return false
	}
	bit := uint16(1 << i)
	if s.Returned&bit != 0 {
		return false
	}
	cost := s.RecoveryPrice(i)
	if s.Mine.Cash < cost {
		return false
	}
	s.Mine.Cash -= cost
	s.Mine.Recovered |= bit
	s.Returned |= bit
	s.Pending &^= bit
	if s.Returned == All {
		s.Golden = true
	}
	return true
}
func (s *State) RecoveryPrice(i int) float64 {
	if s.Sold&(1<<i) == 0 {
		return 0
	}
	return float64(Items[i].Value) / math.Pow10(min(s.Mine.Region, 15))
}
func (s *State) chapterValid() bool {
	e := s.Mine
	if s.Clicker < 0 || s.Clicker > MaxClick || s.PaidClicks < 0 || s.PaidClicks > min(3, s.Clicker) || s.Cooldown < 0 || s.Cooldown > 60000 || s.BoostMS < 0 || s.BoostMS > 19000 || s.BoostMS > s.Cooldown {
		return false
	}
	if !e.Active {
		return e == (Expedition{}) && s.Clicker == s.PaidClicks
	}
	if !s.Home || e.Region < 0 || e.Region > 1_000_000 || e.Elapsed < 0 || e.Cash < 0 || e.Sales < 0 || math.IsNaN(e.Cash+e.Sales) || math.IsInf(e.Cash+e.Sales, 0) || e.Recovered&^s.Returned != 0 || e.Recovered&(s.Given|s.Rewarded) != 0 {
		return false
	}
	for _, lv := range []int{e.Level(false), e.Level(true)} {
		if lv < 0 || lv > 10 {
			return false
		}
	}
	for _, lv := range e.Training {
		if lv < 0 || lv > 10 {
			return false
		}
	}
	return e.Tickets() >= 0 && e.Survey.valid() && e.Badges>>min(len(Sites), e.Region+1) == 0
}
