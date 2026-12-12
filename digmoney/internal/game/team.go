package game

import "math/rand/v2"

var Careers = [9][2]string{
	{"황금 두더지", "지하의 왕"}, {"현장 반장", "건설사 대표"}, {"유통업자", "대기업 회장"},
	{"특급 차장", "은하 철도장"}, {"채굴 AI", "행성 관리 AI"}, {"화석 발굴가", "고대 수호자"},
	{"심해 탐험가", "해저 도시장"}, {"터널 장인", "차원 설계자"}, {"혜성 택배원", "은하 물류왕"},
}

type Route struct {
	Name                       string
	Minutes, Parts, Food, Eggs int
}

var Routes = [...]Route{
	{"동네 폐품 수집", 5, 3, 1, 0}, {"폐광 조사", 30, 12, 4, 1}, {"해저 탐사", 120, 35, 12, 2}, {"달 뒷면 탐사", 480, 90, 24, 4}, {"은하계 원정", 1440, 200, 60, 8},
}

func (s *State) Recruited(i int) bool { return i >= 0 && i < 9 && (i < s.Helpers || s.Mine.Active) }
func (l *Life) Job(i int) string {
	if l.Jobs[i] == 0 {
		return Crew[i+1]
	}
	return Careers[i][l.Jobs[i]-1]
}
func (s *State) Evolve(i int) bool {
	l := &s.L
	if !s.Recruited(i) || l.Jobs[i] >= 2 || l.Trip != 0 && l.Traveler == i {
		return false
	}
	cost := 6 + 18*l.Jobs[i]
	if l.Parts < cost {
		return false
	}
	l.Parts -= cost
	l.Jobs[i]++
	l.Add(Evolution, 1)
	return true
}
func (s *State) Send(i, r int) bool {
	l := &s.L
	if !s.Recruited(i) || l.Trip != 0 || r < 0 || r >= len(Routes) {
		return false
	}
	l.Trip = r + 1
	l.Traveler = i
	l.Arrive = l.Now + int64(Routes[r].Minutes)*60000*int64(100-10*l.Jobs[i])/100
	return true
}
func (s *State) CollectTrip() bool {
	l := &s.L
	if l.Trip == 0 || l.Now < l.Arrive {
		return false
	}
	r := Routes[l.Trip-1]
	l.Parts += r.Parts
	l.Food += r.Food
	l.Eggs += r.Eggs
	s.Pay(s.Reward(10 + l.Trip*20))
	l.Trip = 0
	l.Arrive = 0
	l.Add(Trips, 1)
	return true
}

var Animals = [...]string{"두더지", "진돗개", "고양이", "아기 공룡", "지하 드래곤", "외계인"}
var PetTraits = [...]string{"자동 채굴 +5%", "분실물 발견 10%", "임대료 +10%", "치명타 +0.3%p", "황금맥 +1초", "희귀 광물 확률 증가"}

func (l *Life) PetPower(i int) int {
	if l.Pet != i+1 || l.Pets[i] == 0 {
		return 0
	}
	return 1 + (l.Pets[i]-1)/5
}
func (l *Life) Incubate(i int) bool {
	if i < 0 || i >= 6 || l.Incubating != 0 || l.Eggs <= 0 || l.Pets[i] != 0 {
		return false
	}
	l.Eggs--
	l.Incubating = i + 1
	l.HatchAt = l.Now + int64(i+1)*60000
	return true
}
func (l *Life) Hatch() bool {
	if l.Incubating == 0 || l.Now < l.HatchAt {
		return false
	}
	l.Pet = l.Incubating
	l.Pets[l.Pet-1] = 1
	l.HatchAt = 0
	l.Incubating = 0
	return true
}
func (l *Life) Feed(i int) bool {
	if i < 0 || i >= 6 || l.Pets[i] == 0 || l.Food <= 0 {
		return false
	}
	l.Food--
	if l.Pets[i] < 11 {
		l.Pets[i]++
	} else {
		l.Parts++
	}
	l.Add(Fed, 1)
	return true
}

var GearNames = [...]string{"엄마의 국자", "자석 삽", "복제 삽", "야근용 드릴", "시간의 숟가락", "블랙홀 삽"}
var Rarity = [...]string{"일반", "고급", "희귀", "영웅", "전설", "신화"}
var Traits = [...]string{"치명타 확률 증가", "희귀 광물 확률 증가", "한 번에 두 삽 채굴", "오프라인 비율 증가", "황금맥 충전 단축", "광물 추가 수집"}

func (l *Life) Grade(i int) int {
	for r := 5; r >= 0; r-- {
		if l.Gear[i][r] > 0 {
			return r
		}
	}
	return -1
}
func (l *Life) GearPower(i int) int {
	if l.Equipped != i+1 {
		return 0
	}
	return 1 + l.Grade(i)
}
func (l *Life) Craft(i int) bool {
	if i < 0 || i >= 6 || l.Parts < 2 {
		return false
	}
	l.Parts -= 2
	l.Gear[i][0]++
	l.Add(Crafted, 1)
	if l.Equipped == 0 {
		l.Equipped = i + 1
	}
	return true
}
func (l *Life) Fuse(i int) int {
	if i < 0 || i >= 6 {
		return 0
	}
	total := 0
	for r := 0; r < 5; r++ {
		n := l.Gear[i][r] / 2
		l.Gear[i][r] %= 2
		l.Gear[i][r+1] += n
		total += n
	}
	l.Add(Fused, total)
	return total
}
func (s *State) Hand() float64 {
	l := &s.L
	v := 1 + .01*float64(l.Leeks+l.House) + .005*float64(l.Total[Gems]+l.Total[Bosses])
	for _, place := range l.Placed {
		if place > 0 {
			v += .01
		}
	}
	if l.RichUntil > l.Now {
		v *= 2
	}
	return v
}
func (s *State) Idle() float64 {
	l := &s.L
	v := 1 + .05*float64(l.PetPower(0)) + .01*float64(l.Total[Evolution])
	if l.SpaUntil > l.Now {
		v *= 2
	}
	return v
}
func (l *Life) OpenAlien() int { i := rand.IntN(6); l.Gear[i][1]++; return i }
