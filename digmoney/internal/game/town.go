package game

import (
	"math"
	"math/rand/v2"
)

type Asset struct {
	Name  string
	Price float64
}

var Estate = [...]Asset{
	{"동네 자판기", 1e5}, {"붕어빵 노점", 1e6}, {"편의점", 1e8},
	{"PC방", 5e8}, {"아파트", 3e9}, {"백화점", 1e11}, {"대기업", 1e13}, {"달 토끼 농장 본사", 1e17}, {"은하계 쇼핑몰", 1e20},
}
var Houses = [...]Asset{
	{"반지하", 0}, {"옥탑방", 3e4}, {"원룸", 3e5}, {"빌라", 2e7}, {"아파트", 5e8}, {"펜트하우스", 2e10}, {"대저택", 3e12}, {"개인 섬", 5e15}, {"우주정거장", 8e18}, {"개인 행성", 1e22},
}
var Gifts = [...]Asset{{"안마의자", 5e5}, {"냉장고", 3e6}, {"자동차", 5e7}, {"전용기", 1e10}}
var Mom = [...]string{"대파 사 오랬더니 집을 사 왔네?", "한 번 앉으니까 일어나기 싫다!", "이제 대파 천 단도 들어가겠어.", "장을 보러 드라이브 좀 다녀올게.", "기장님, 다음 목적지는 달동네예요."}

func (s *State) Local(n float64) float64 { return n / math.Pow10(min(280, s.Mine.Region)) }
func (s *State) EstateCost(i int) float64 {
	v := s.Local(Estate[i].Price)
	if s.L.Buildings[i] > 0 {
		v *= float64(s.L.Buildings[i]) * .5
	}
	return v
}
func (s *State) Invest(i int) bool {
	l := &s.L
	if i < 0 || i >= 9 || l.Buildings[i] >= 3 || !s.Spend(s.EstateCost(i)) {
		return false
	}
	if l.Buildings[i] == 0 {
		l.BoughtAt[i] = l.Now
	}
	l.Buildings[i]++
	l.Add(Properties, 1)
	return true
}
func (s *State) Value(i int) float64 {
	l := &s.L
	if l.Buildings[i] == 0 {
		return 0
	}
	base := s.Local(Estate[i].Price) * []float64{0, 1, 1.5, 2.5}[l.Buildings[i]]
	age := max(0, l.Now-l.BoughtAt[i])
	return base * (.8 + min(.45, float64(age)/3600000*.25) + .05*math.Sin(float64(l.Now/60000+int64(i*13))))
}
func (s *State) SellProperty(i int) bool {
	if i < 0 || i >= 9 || s.L.Buildings[i] == 0 {
		return false
	}
	n := s.Value(i)
	// Converting a building back to cash is not a delivery.
	if s.Mine.Active {
		s.Mine.Cash += n
	} else {
		s.L.Side += int64(n)
	}
	s.L.Buildings[i] = 0
	s.L.BoughtAt[i] = 0
	return true
}
func (l *Life) Rent() float64 {
	sum := 0
	for i, n := range l.Buildings {
		sum += n * (2 + i)
	}
	return float64(sum) * .1 * (1 + .1*float64(l.PetPower(2)))
}
func (s *State) Move() bool {
	if s.L.House >= 9 || !s.Spend(s.Local(Houses[s.L.House+1].Price)) {
		return false
	}
	s.L.House++
	s.L.Reaction = 0
	return true
}

// Positions 1..4 on the floor. Move existing furniture by swapping pieces.
func (s *State) Decorate(i, place int) bool {
	if i < 0 || i >= 4 || place < 1 || place > 4 {
		return false
	}
	l := &s.L
	if l.Placed[i] == 0 {
		for _, slot := range l.Placed {
			if slot == place {
				return false
			}
		}
		if !s.Spend(s.Local(Gifts[i].Price)) {
			return false
		}
	} else {
		for j, slot := range l.Placed {
			if slot == place {
				l.Placed[j] = l.Placed[i]
				break
			}
		}
	}
	l.Placed[i] = place
	l.Reaction = i + 1
	return true
}
func (s *State) Worth() float64 {
	n := s.Cash() + s.Local(Houses[s.L.House].Price)
	for i := range Estate {
		n += s.Value(i)
	}
	for i, q := range s.L.Ore {
		n += float64(q) * s.Quote(i)
	}
	for i, pos := range s.L.Placed {
		if pos != 0 {
			n += s.Local(Gifts[i].Price)
		}
	}
	return n
}

var Minerals = [...]string{"철", "구리", "금", "다이아몬드", "운석", "암흑물질"}
var News = [...]string{"화성 아파트 착공", "달 전선 교체", "왕관 주문 폭주", "우주 결혼식 유행", "혜성 박람회 개막", "블랙홀 신메뉴 출시"}
var SellModes = [...]string{"보관", "모두 판매", "시세 130% 이상", "급등 종목만"}

func (l *Life) Hot() int { return int(l.Now / 180000 % 6) }
func (l *Life) PricePct(i int) int {
	if l.Hot() == i {
		return 230
	}
	return 70 + int((l.Now/180000*37+int64(i*53))%81)
}
func (s *State) Quote(i int) float64 {
	// Ore is priced by the local exchange. New markets open with each chapter.
	base := float64(60 * (1 + s.Zone()*s.Zone()))
	if s.Mine.Active {
		base = float64(s.Mine.Site().Quota) * .000012
	}
	return math.Ceil(base * float64([6]int{1, 2, 4, 9, 16, 30}[i]) * float64(s.L.PricePct(i)) / 100)
}
func (l *Life) Capacity() int { return 30 + 30*l.Storage }
func (l *Life) Stock() int {
	sum := 0
	for _, q := range l.Ore {
		sum += q
	}
	return sum
}
func (s *State) SellOre(i int) bool {
	l := &s.L
	if i < 0 || i >= 6 || l.Ore[i] == 0 {
		return false
	}
	s.Pay(float64(l.Ore[i]) * s.Quote(i))
	l.Add(Traded, l.Ore[i])
	l.Ore[i] = 0
	return true
}
func (s *State) Liquidate() {
	l := &s.L
	if l.AutoSell == 0 {
		return
	}
	for i := range l.Ore {
		if l.PricePct(i) >= [...]int{0, 0, 130, 230}[l.AutoSell] {
			s.SellOre(i)
		}
	}
}
func (s *State) gather() {
	l := &s.L
	rare := l.PetPower(5) + l.GearPower(1)
	if rand.IntN(5) == 0 {
		l.Parts++
	}
	if rand.IntN(12) == 0 {
		l.Food++
	}
	if rand.IntN(40) == 0 {
		l.Eggs++
	}
	for n := 0; n < 1+(l.GearPower(5)+1)/2; n++ {
		roll := rand.IntN(1000) + rare*6
		i := 0
		switch {
		case roll >= 990:
			i = 5
		case roll >= 960:
			i = 4
		case roll >= 880:
			i = 3
		case roll >= 710:
			i = 2
		case roll >= 430:
			i = 1
		}
		if l.Stock() >= l.Capacity() {
			// Overflow is smelted so a full warehouse never stops progress.
			if rand.IntN(4) == 0 {
				l.Parts++
			}
			continue
		}
		l.Ore[i]++
		l.Add(Nuggets, 1)
		s.Liquidate()
	}
	if n := l.PetPower(1); n > 0 && rand.IntN(10) < n {
		l.RecoveredGoods++
		l.Parts += 2
		s.Pay(s.Reward(3))
	}
}
func (s *State) Expand() bool {
	l := &s.L
	if l.Storage >= 8 || l.Parts < 3+l.Storage*2 {
		return false
	}
	l.Parts -= 3 + l.Storage*2
	l.Storage++
	return true
}
