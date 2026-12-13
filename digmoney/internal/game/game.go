// Package game contains the deterministic economy. Work is measured in
// 1/80000ths so a millisecond at 5% bonus and 1/4 speed is still exact.
package game

import (
	"math"
	"math/bits"
)

const (
	Unit    int64 = 80000
	Leek    int64 = 20_000_000
	MaxAway int64 = 7_200_000
)

type Layer struct {
	Name, Intro                string
	Start, End, Hardness, Rate int64
}

var Layers = [...]Layer{
	{"뒷마당", "엄마, 진짜 돈이 나오는데?", 0, 20, 10, 10},
	{"문방구", "지하에도 문방구가 있어?", 20, 100, 30, 20},
	{"폐역", "막차가 아직도 안 왔대.", 100, 300, 80, 50},
	{"공룡 목욕탕", "등 좀 밀어 달라는데…", 300, 600, 250, 100},
	{"지하 달동네", "가게가 천장에 붙어 있어!", 600, 1000, 900, 200},
}
var Tools = [...]string{"밥숟가락", "모종삽", "눈삽", "공사장 삽", "전동삽", "소형 굴착기", "쌍드릴", "산맥 분쇄기", "지각 믹서", "행성 착즙기"}
var Crew = [...]string{"없음", "옆집 두더지", "삽 든 동생", "문방구 사장님", "막차 기관사", "야근 로봇", "때밀이 공룡", "굴착 문어", "지하철 공사단", "내핵 배달부"}
var ToolCost = [...]int64{0, 200, 1000, 12000, 15000, 200000, 220000, 1875000, 2125000, 16200000}
var HireCost = [...]int64{0, 800, 9000, 12000, 160000, 220000, 1500000, 2000000, 14400000, 18000000}
var Power = [...]int64{1, 2, 4, 7, 12, 20, 34, 56, 92, 150}
var Auto = [...]int64{0, 2, 6, 12, 22, 38, 64, 108, 180, 300}

type Item struct {
	Depth, Value       int64
	Name, Owner, Reply string
}

var Items = [...]Item{
	{5, 200, "짝 잃은 장갑", "옆집 두더지", "이제 반대쪽 손만 시려요."},
	{15, 200, "아빠의 비상금", "아빠", "엄마는 모르지?"},
	{30, 3600, "당첨 딱지", "문방구 주인", "당첨이네. 한 번 더 뽑아."},
	{65, 3600, "전설의 지우개", "짝꿍", "이거 빌려 간 게 몇 학년 때더라?"},
	{120, 60000, "마지막 승차권", "막차 승객", "이 열차, 아직도 안 왔어요?"},
	{220, 60000, "역장님의 가발", "역장", "오늘은 모자를 벗어도 되겠군."},
	{330, 625000, "공룡 유치", "아기 공룡", "베개 밑에 두면 뭐가 와요?"},
	{475, 625000, "초대형 때수건", "때밀이 공룡", "혼자선 등이 안 닿아."},
	{640, 6300000, "달 모양 열쇠", "달동네 집주인", "문은 저기 천장에 있어요."},
	{820, 6300000, "엄마의 장바구니", "엄마", "거기까지 갔으면 대파 좀 사 와."},
}

const All uint16 = 1<<len(Items) - 1

type Run struct {
	Work, Mined, Sales, Tips, Spent, TimeMS int64
	Tool, Helpers                           int
	Pending, Sold, Given, Rewarded          uint16
	UsedAway, Home                          bool
}
type State struct {
	L                     Life
	Mine                  Expedition
	Clicker, PaidClicks   int
	PausedClick, MusicOff bool
	BoostMS, Cooldown     int64
	Run
	Version                            int
	Seen, Returned                     uint16
	Rebirths                           int
	BestMS, Highest, SavedAt           int64
	Golden, Silent, Still, NoVibration bool
}

const SaveVersion = 4

func New() State               { return State{Version: SaveVersion} }
func Count(mask uint16) int    { return bits.OnesCount16(mask) }
func (s *State) Mult20() int64 { return int64(20 + Count(s.Returned) + 10*min(s.Rebirths, 3)) }
func (s *State) Mult() float64 { return float64(s.Mult20()) / 20 }
func (s *State) Money() int64  { return s.Mined/Unit + s.Sales + s.Tips - s.Spent + s.L.Side }
func At(depth int64) (work int64) {
	for _, l := range Layers {
		work += (min(depth, l.End) - l.Start) * l.Hardness * Unit
		if depth <= l.End {
			break
		}
	}
	return
}

var Bottom = At(1000)

func (s *State) Done() bool { return s.Work >= Bottom }
func (s *State) Zone() int {
	for i, l := range Layers {
		if s.Work < At(l.End) {
			return i
		}
	}
	return len(Layers) - 1
}
func (s *State) Layer() Layer { return Layers[s.Zone()] }
func Depth(work int64) float64 {
	for _, l := range Layers {
		if work <= At(l.End) {
			return float64(l.Start) + float64(work-At(l.Start))/float64(Unit*l.Hardness)
		}
	}
	return 1000
}
func (s *State) Depth() float64 { return Depth(s.Work) }
func (s *State) Buy(hire bool) bool {
	level, prices := &s.Tool, ToolCost
	if hire {
		level, prices = &s.Helpers, HireCost
	}
	if s.Done() || *level >= len(prices)-1 || s.Money() < prices[*level+1] {
		return false
	}
	*level++
	s.Spent += prices[*level]
	return true
}
func (s *State) Resolve(index int, give bool) bool {
	if index < 0 || index >= len(Items) || s.Home {
		return false
	}
	mask := uint16(1 << index)
	if s.Pending&mask == 0 {
		return false
	}
	s.Pending &^= mask
	if give {
		s.Returned |= mask
		s.Given |= mask
	} else {
		s.Sold |= mask
		s.Sales += Items[index].Value
	}
	return true
}
func (s *State) excavate(amount int64) {
	before := s.Work
	for amount > 0 && !s.Done() {
		layer := s.Layer()
		part := min(amount, At(layer.End)-s.Work)
		s.Mined += part * layer.Rate
		amount -= part
		s.Work += part
	}
	if s.Work == before {
		return
	}
	s.Highest = max(s.Highest, s.Work)
	for i, item := range Items {
		w := At(item.Depth)
		if before >= w || s.Work < w {
			continue
		}
		bit := uint16(1 << i)
		s.Seen |= bit
		if s.Returned&bit != 0 {
			s.Tips += item.Value
			s.Rewarded |= bit
		} else {
			s.Pending |= bit
		}
	}
	if s.Done() && !s.UsedAway && (s.BestMS == 0 || s.TimeMS < s.BestMS) {
		s.BestMS = max(1, s.TimeMS)
	}
}
func (s *State) Dig() { s.dig(1) }
func (s *State) dig(factor float64) {
	if s.Mine.Active {
		tap, _ := s.Rates()
		s.collect(tap * float64(s.Burst()) * factor)
		return
	}
	s.excavate(int64(float64(Power[s.Tool]*s.Mult20()*(Unit/20)*s.Burst()) * s.Hand() * factor))
}
func (s *State) Advance(ms int64) {
	if ms <= 0 || s.Work == 0 || s.Done() && !s.Mine.Active {
		return
	}
	boosted := min(ms, s.BoostMS)
	s.BoostMS -= boosted
	s.Cooldown = max(0, s.Cooldown-ms)
	if s.Mine.Active {
		s.Mine.Elapsed += ms
		s.Mine.Survey.Wait = max(0, s.Mine.Survey.Wait-ms)
		s.produce(boosted, float64(s.BoostFactor()))
		s.produce(ms-boosted, 1)
		return
	}
	s.advanceMine(boosted, 3)
	s.advanceMine(ms-boosted, 1)
}
func (s *State) advanceMine(ms, mult int64) {
	if ms <= 0 || s.Done() {
		return
	}
	speed := s.DigSpeed() * float64(s.Mult20()*(Unit/20000)*mult)
	if speed > 0 {
		ms = min(ms, int64(math.Ceil((float64(Bottom-s.Work)-s.L.AutoFraction)/speed)))
	}
	s.TimeMS += ms
	amount := float64(ms)*speed + s.L.AutoFraction
	s.L.AutoFraction = amount - math.Floor(amount)
	s.excavate(int64(amount))
}

type Away struct {
	Revenue      float64
	Orders       int
	Distance     float64
	Earned, Tips int64
	Found        int
}

func (s *State) Resume(now int64) Away {
	elapsed := now - s.SavedAt
	before, orders := s.Mine.Cash, s.Mine.OrdersDone()
	cash := s.Money()
	s.TickLife(now, true)
	s.SavedAt = max(s.SavedAt, now)
	if elapsed > 0 && s.Mine.Active {
		s.Mine.Survey.Wait = max(0, s.Mine.Survey.Wait-elapsed)

		s.produce(min(elapsed, int64(s.Mine.AwayHours())*3600000), s.AwayRate())
		return Away{Revenue: s.Mine.Cash - before, Orders: s.Mine.OrdersDone() - orders}
	}
	elapsed = min(MaxAway, elapsed)
	if elapsed <= 0 || s.AutoPower() == 0 || s.Done() {
		return Away{Earned: s.Money() - cash}
	}
	depth, tips, n := s.Depth(), s.Tips, Count(s.Pending)
	s.UsedAway = true
	s.excavate(min(int64(float64(elapsed*s.Mult20())*s.DigSpeed()*s.AwayRate()*4), At(s.Layer().End)-s.Work))
	return Away{Distance: s.Depth() - depth, Earned: s.Money() - cash - (s.Tips - tips), Tips: s.Tips - tips, Found: Count(s.Pending) - n}
}
func (s *State) GoHome() bool {
	if !s.Done() || s.Home || s.Money() < Leek {
		return false
	}
	s.Spent += Leek
	s.Home = true
	if s.Returned == All {
		s.Golden = true
	}
	return true
}
