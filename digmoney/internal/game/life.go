package game

import (
	"fmt"
	"math"
	"math/rand/v2"
)

// All amounts after departure are expressed in the current mine's units.
// Physical goods remain in the player's inventory between regions.
type Life struct {
	Duel                                   BossRound
	PracticeBest                           [12]int64
	Online, Now, LastTap, DigMS, EventMS   int64
	RecoveredGoods                         int
	Day, CheckDay                          int64
	Today                                  [Topics]int
	Total                                  [Topics]int
	Daily                                  uint8
	Side, ExtraEarned                      int64
	AutoFraction, RentFraction, Past, Peak float64
	Combo, Crit, Parts, Food, Eggs, Leeks  int
	Buildings                              [9]int
	BoughtAt                               [9]int64
	House                                  int
	Placed                                 [4]int
	Reaction                               int
	Storage, AutoSell                      int
	Ore                                    [6]int
	Events                                 [8]int
	Code, Guess                            int
	RichUntil, SpaUntil, SaleUntil         int64
	Jobs                                   [9]int
	Trip, Traveler                         int
	Arrive                                 int64
	Pets                                   [6]int
	Pet, Incubating                        int
	HatchAt                                int64
	Gear                                   [6][6]int
	Equipped                               int
	Boss, Result                           int
	BossHP                                 float64
	Deadline                               int64
	Defeated                               uint16
	Hidden                                 [3]uint16
	Outfit, Title, Auto, Batch             int
}

const (
	Taps = iota
	Critical
	Streak
	Nuggets
	Traded
	Crafted
	Fused
	Discoveries
	Trips
	Fed
	Evolution
	Contracts
	Bosses
	Homes
	Properties
	ReturnCount
	Attends
	Quests
	PlayMins
	Gems
	MapStars
	Topics
)

type Goal struct {
	Name   string
	Values [10]int
}

var Goals = [Topics]Goal{
	{"손끝의 장인", [10]int{1, 50, 200, 500, 1000, 3000, 5000, 10000, 30000, 100000}},
	{"행운의 한 삽", [10]int{1, 3, 10, 30, 60, 100, 200, 500, 1000, 3000}},
	{"최고 콤보", [10]int{3, 5, 10, 15, 20, 30, 40, 60, 80, 100}},
	{"광물 채집", [10]int{1, 5, 20, 50, 100, 200, 500, 1000, 3000, 10000}},
	{"광물 상인", [10]int{1, 10, 30, 60, 100, 200, 500, 1000, 3000, 6000}},
	{"공방 단골", [10]int{1, 3, 6, 10, 20, 40, 80, 120, 300, 600}},
	{"합성 기술자", [10]int{1, 2, 5, 10, 20, 40, 60, 100, 200, 400}},
	{"지하 탐험가", [10]int{1, 3, 5, 10, 20, 50, 100, 200, 500, 1000}},
	{"파견 대장", [10]int{1, 2, 3, 5, 8, 12, 20, 30, 60, 100}},
	{"사육사", [10]int{1, 3, 6, 10, 15, 20, 30, 40, 50, 60}},
	{"직업의 달인", [10]int{1, 2, 3, 4, 5, 6, 9, 12, 15, 18}},
	{"납품의 달인", [10]int{1, 3, 5, 10, 15, 20, 30, 40, 50, 60}},
	{"광산 해결사", [10]int{1, 2, 3, 4, 5, 6, 7, 8, 10, 12}},
	{"우리 집 마련", [10]int{1, 2, 3, 4, 5, 6, 7, 8, 9, 10}},
	{"부동산 재벌", [10]int{1, 2, 3, 4, 5, 7, 10, 14, 20, 27}},
	{"분실물 센터", [10]int{1, 2, 3, 4, 5, 6, 7, 8, 9, 10}},
	{"꾸준한 출근", [10]int{1, 2, 3, 5, 7, 10, 14, 21, 25, 30}},
	{"의뢰 전문가", [10]int{1, 3, 5, 8, 12, 18, 24, 36, 60, 90}},
	{"현장 근속", [10]int{1, 5, 10, 20, 30, 60, 120, 240, 600, 1200}},
	{"비밀 광맥", [10]int{1, 2, 3, 4, 5, 6, 8, 10, 12, 15}},
	{"광맥 측량사", [10]int{1, 2, 3, 4, 5, 6, 7, 8, 10, 12}},
}
var Titles = [...]string{"흙수저", "동네 일꾼", "땅부자", "지하 시장", "지구 주인", "우주 건물주", "대파의 신"}
var Outfits = [...]string{"작업복", "정장", "황금 왕관", "우주복"}
var TitleAt = [...]int{0, 10, 30, 55, 85, 120, 165}
var Tasks = [...]struct {
	Topic, Goal int
	Name        string
}{
	{Taps, 50, "직접 50번 파기"}, {Nuggets, 5, "광물 5개 채집"}, {Discoveries, 1, "사건 1건 해결"},
	{Critical, 3, "치명타 3번"}, {Traded, 3, "광물 3개 판매"}, {Crafted, 1, "특수 장비 제작"},
	{Streak, 20, "20콤보 달성"}, {PlayMins, 4, "4분간 게임하기"}, {Fed, 1, "펫 먹이 주기"},
}

func (l *Life) Add(key, n int) { l.Total[key] += n; l.Today[key] += n }
func (s *State) Progress(key int) int {
	l := &s.L
	switch key {
	case ReturnCount:
		return Count(s.Returned)
	case Homes:
		return l.House + 1
	case MapStars:
		return Count(s.Mine.Badges)
	case Contracts:
		return s.Mine.Region*5 + s.Mine.OrdersDone()
	default:
		return l.Total[key]
	}
}
func (s *State) Rank(key int) int {
	p := s.Progress(key)
	for i, n := range Goals[key].Values {
		if p < n {
			return i
		}
	}
	return 10
}
func (s *State) Stars() int {
	n := 0
	for i := range Topics {
		n += s.Rank(i)
	}
	return n
}
func (l *Life) Task(i int) int { return (int(l.Day%9) + i*3) % 9 }
func (l *Life) TaskReady(i int) bool {
	q := Tasks[l.Task(i)]
	return l.Daily&(1<<i) == 0 && l.Today[q.Topic] >= q.Goal
}
func (l *Life) BonusDay() int {
	n := l.Total[Attends] + 1
	if n%30 == 0 {
		return 30
	}
	if n%7 == 0 {
		return 7
	}
	return 0
}
func (l *Life) CheckIn() bool {
	if l.Day <= l.CheckDay {
		return false
	}
	special := l.BonusDay()
	l.CheckDay = l.Day
	l.Add(Attends, 1)
	l.Parts += 5
	l.Food += 3
	l.Eggs++
	if special > 0 {
		l.Parts += special * 2
		l.Eggs += 2
		l.Food += special
	}
	return true
}
func (l *Life) Redeem(i int) bool {
	if i < 0 || i >= 3 || !l.TaskReady(i) {
		return false
	}
	l.Daily |= 1 << i
	l.Add(Quests, 1)
	l.Parts += 4
	l.Food += 2
	if l.Daily == 7 {
		l.Eggs++
		l.Parts += 8
	}
	return true
}
func (s *State) Wardrobe(i int) bool {
	switch i {
	case 0:
		return true
	case 1:
		return s.L.House >= 2
	case 2:
		return s.Stars() >= 50
	case 3:
		return s.Mine.Region >= 2
	}
	return false
}
func (l *Life) Seconds(until int64) int64 { return max(0, (until-l.Now+999)/1000) }

// Early helpers move a fixed volume. Auto taps also inherit tool and home bonuses.
func (s *State) DigSpeed() float64 {
	return (float64(Auto[s.Helpers]) + float64(Power[s.Tool]*int64(s.Clicks()))*s.Hand()) * s.Idle()
}
func (s *State) RatesNow() (float64, float64) {
	if s.Mine.Active {
		return s.Rates()
	}
	if s.Done() {
		return 0, 0
	}
	k := float64(s.Layer().Rate) * s.Mult()
	auto := s.DigSpeed() * k
	return float64(Power[s.Tool]) * k * s.Hand(), auto + max(100., auto)*s.L.Rent()/100
}
func (s *State) Cash() float64 {
	if s.Mine.Active {
		return s.Mine.Cash
	}
	return float64(s.Money())
}
func (s *State) Income() float64 {
	if s.Mine.Active {
		return s.L.Past + s.Mine.Sales
	}
	return float64(s.Mined/Unit + s.Sales + s.Tips + s.L.ExtraEarned)
}

// The original chapter has finite ore. Protect the leek even if every
// regular tool, helper and clicker has already been bought.
func (s *State) Budget() float64 {
	if s.Mine.Active {
		return s.Cash()
	}
	return min(s.Cash(), float64(1070000+s.L.Side))
}
func (s *State) Spend(n float64) bool {
	if n < 0 || s.Budget() < n {
		return false
	}
	if s.Mine.Active {
		s.Mine.Cash -= n
	} else {
		s.L.Side -= int64(math.Ceil(n))
	}
	return true
}
func (s *State) Pay(n float64) {
	if n <= 0 {
		return
	}
	if s.Mine.Active {
		s.collect(n)
		return
	}
	k := int64(min(n, 1e15))
	s.L.Side += k
	s.L.ExtraEarned += k
}

// Only rescale monetary records when crossing an order of magnitude.
func (s *State) Travel() bool {
	if !s.Mine.CanTravel() {
		return false
	}
	old := s.Income()
	if !s.Mine.Travel() {
		return false
	}
	s.L.Past = old / 10
	s.L.Peak /= 10
	return true
}
func (s *State) Reward(seconds int) float64 {
	p, q := s.RatesNow()
	if s.Mine.Active {
		return math.Min((p+q)*float64(seconds), float64(s.Mine.Site().Quota)*.045)
	}
	return max(100, math.Floor((p+q)*float64(seconds)/4))
}
func (s *State) BuyMany(plant bool, maxCount int) int {
	n := 0
	for n < maxCount {
		if s.Mine.Active {
			if !s.Mine.buyUpgrade(plant, s.UpgradePrice(plant)) {
				break
			}
		} else if !s.Buy(plant) {
			break
		}
		n++
	}
	return n
}

var BatchSize = [...]int{1, 10, 100}
var AutoModes = [...]string{"끄기", "한 삽 우선", "자동 수입 우선", "균형 성장"}

func (s *State) Automate() int {
	l := &s.L
	if l.Auto == 0 || s.Work < At(100) || (!s.Mine.Active && s.Done()) {
		return 0
	}
	n := 0
	for n < 20 {
		plant := l.Auto == 2
		if l.Auto == 3 {
			plant = s.Tool > s.Helpers
			if s.Mine.Active {
				plant = s.Mine.Drill > s.Mine.Plant
			}
		}
		// Keep the acquisition cost once the last order is complete.
		if s.Mine.Active && s.Mine.OrdersDone() == 5 {
			break
		}
		if s.BuyMany(plant, 1) == 0 && s.BuyMany(!plant, 1) == 0 {
			break
		}
		n++
	}
	return n
}
func (s *State) Strike(now int64) int {
	l := &s.L
	l.Add(Taps, 1)
	if now-l.LastTap > 1000 || now < l.LastTap {
		l.Combo = 0
	}
	l.LastTap = now
	l.Combo = min(100, l.Combo+1)
	l.Crit = 1
	l.Today[Streak] = max(l.Today[Streak], l.Combo)
	l.Total[Streak] = max(l.Total[Streak], l.Combo)
	bonus := 1.
	if s.Work >= At(20) {
		if rand.IntN(800) == 0 {
			l.FindEvent()
		}
		bonus += float64(l.Combo/10) * .02
		roll := rand.IntN(10000)
		switch {
		case roll < 1:
			l.Crit = 100
		case roll < 20+25*l.GearPower(0):
			l.Crit = 10
		case roll < 100+30*l.PetPower(3)+25*l.GearPower(0):
			l.Crit = 5
		}
		if l.Crit > 1 {
			l.Add(Critical, 1)
		}
		if n := l.GearPower(2); n > 0 {
			bonus *= 2 + .05*float64(n-1)
		}
	}
	s.dig(bonus * float64(l.Crit))
	return l.Crit
}

func (s *State) TickLife(now int64, away bool) {
	l := &s.L
	if now <= l.Now {
		return
	}
	dt := now - l.Now
	bossElapsed := dt
	if l.Now == 0 {
		dt = 0
	}
	if away {
		limit := MaxAway
		if s.Mine.Active {
			limit = int64(s.Mine.AwayHours()) * 3600000
		}
		dt = min(dt, limit)
	}
	day := 1 + (now+9*3600000)/86400000
	if day > l.Day {
		l.Day = day
		l.Daily = 0
		l.Today = [Topics]int{}
	}
	l.Now = now
	if l.Boss > 0 {
		s.advanceBoss(bossElapsed)
	}
	if now-l.LastTap > 1000 {
		l.Combo = 0
		l.Crit = 0
	}

	if s.Work == 0 || dt <= 0 {
		return
	}
	if l.AutoSell > 0 {
		s.Liquidate()
	}
	tap, auto := s.RatesNow()
	l.Peak = max(l.Peak, auto*float64(s.Burst()))
	if !s.Mine.Active && auto > 0 {
		rate := max(100., s.DigSpeed()*float64(s.Layer().Rate)*s.Mult()) * l.Rent() / 100
		if away {
			rate *= s.AwayRate()
		}
		l.RentFraction += rate * float64(dt) / 1000
		if l.RentFraction >= 1 {
			s.Pay(math.Floor(l.RentFraction))
			l.RentFraction = math.Mod(l.RentFraction, 1)
		}
	}
	if away && auto == 0 {
		return
	}
	if away {
		dt = int64(float64(dt) * s.AwayRate())
	}
	if !away {
		l.Online += dt
		l.Add(PlayMins, int(l.Online/60000))
		l.Online %= 60000
	}
	// Ignore extra time at the greengrocer, where production is suspended.
	if tap == 0 {
		return
	}
	ore := int((l.DigMS+dt)/20000 - l.DigMS/20000)
	l.DigMS += dt
	if s.Work >= At(20) {
		for range ore {
			s.gather()
		}
		l.EventMS += dt
		for l.EventMS >= 90000 {
			l.EventMS -= 90000
			l.FindEvent()
		}
	}
}
func (s *State) AwayRate() float64 {
	rate := .25
	if s.Mine.Active {
		rate = float64(s.Mine.AwayPct()) / 100
	}
	return min(1, rate+float64(s.L.GearPower(3))*.025)
}
func (l *Life) Pending() int {
	sum := 0
	for _, n := range l.Events {
		sum += n
	}
	return sum
}
func (l *Life) Valid() bool {
	if l.CheckDay < 0 || l.CheckDay > l.Day || l.Online < 0 || l.Online >= 60000 || l.AutoFraction < 0 || l.AutoFraction >= 1 || l.RentFraction < 0 || l.RentFraction >= 1 || l.Now < 0 || l.DigMS < 0 || l.DigMS > 1e15 || l.EventMS < 0 || l.EventMS >= 90000 || l.Day < 0 || l.Side < -1070000 || l.Side > 1e17 || l.ExtraEarned < 0 || l.ExtraEarned > 1e17 || l.Past < 0 || l.Peak < 0 || l.Daily > 7 {
		return false
	}
	ok := func(n, maxVal int) bool { return n >= 0 && n <= maxVal }
	if !ok(l.House, 9) || !ok(l.Outfit, 3) || !ok(l.Title, len(Titles)-1) || !ok(l.Batch, 2) || !ok(l.Auto, 3) || !ok(l.Pet, 6) || !ok(l.Incubating, 6) || !ok(l.Equipped, 6) || !ok(l.Trip, 5) || !ok(l.Traveler, 8) || !ok(l.Boss, len(Sites)) || !ok(l.Storage, 8) || !ok(l.AutoSell, 3) || !ok(l.Guess, 9) || !ok(l.Code, 9) || !ok(l.Reaction, 4) || l.Parts < 0 || l.Food < 0 || l.Eggs < 0 || l.Leeks < 0 || l.Leeks > 10 || l.Defeated>>12 != 0 {
		return false
	}
	for i, n := range l.Buildings {
		if !ok(n, 3) || l.BoughtAt[i] < 0 || !ok(l.Jobs[i], 2) {
			return false
		}
	}
	var occupied [5]bool
	for _, n := range l.Placed {
		if n == 0 {
			continue
		}
		if !ok(n, 4) || occupied[n] {
			return false
		}
		occupied[n] = true
	}
	if l.Stock() > l.Capacity() || l.Pet != 0 && l.Pets[l.Pet-1] == 0 || l.Equipped != 0 && l.Grade(l.Equipped-1) < 0 {
		return false
	}
	if l.Boss != 0 && (l.BossHP <= 0 || l.BossHP > 100 || (!l.Duel.Practice && l.Cleared(l.Boss-1))) {
		return false
	}
	for j, n := range l.Total {
		if n < 0 || l.Today[j] < 0 {
			return false
		}
	}
	for _, n := range l.Ore {
		if !ok(n, 1000) {
			return false
		}
	}
	for _, n := range l.Events {
		if !ok(n, 24) {
			return false
		}
	}
	for _, n := range l.Pets {
		if !ok(n, 11) {
			return false
		}
	}
	for _, items := range l.Gear {
		for _, n := range items {
			if !ok(n, 10000000) {
				return false
			}
		}
	}
	for _, n := range l.Hidden {
		if n>>5 != 0 {
			return false
		}
	}
	return l.Pending() <= 24 && l.Duel.valid()
}
func (l *Life) Supplies() string {
	return fmt.Sprintf("부품 %d   먹이 %d   알 %d", l.Parts, l.Food, l.Eggs)
}

func (s *State) UpgradePrice(plant bool) float64 {
	cost := s.Mine.Price(plant)
	if s.L.SaleUntil > s.L.Now {
		cost *= .7
	}
	return cost
}
