package game

import (
	"fmt"
	"math/rand/v2"
)

var BossNames = [...]string{"불멸의 맥반석", "자석 발전기", "초대형 찹쌀떡", "거대 대파 뿌리", "혜성 금고", "천둥 구름", "거대 얼음 고리", "얼음 고래", "반송된 소포", "태양 흑점", "은하 치즈", "무한 리필 대파국"}

func (l *Life) Cleared(i int) bool { return l.Defeated&(1<<i) != 0 }
func (s *State) BossOpen(i int) bool {
	e := &s.Mine
	return i >= 0 && i < len(Sites) && e.Active && (i < e.Region || i == e.Region && e.OrdersDone() >= 4)
}

const BossDuration int64 = 20000
const (
	Stone = iota
	Magnet
	Cake
	Roots
	Vault
	Storm
	Orbit
	Whale
	Parcel
	Sun
	Cheese
	Soup
)

type BossRule struct {
	Game, Hint string
	Buttons    int
}

var Rules = [...]BossRule{
	{"압력 맞추기", "초록 칸에서 누르세요. 노란 칸은 강타!", 1},
	{"극성 뒤집기", "첫 자석과 반대 극을 누르세요. N은 S, S는 N!", 2},
	{"달떡 늘리기", "한 번 눌러 늘리고 초록 칸에서 다시 누르세요.", 1},
	{"대파 뽑기", "네 구멍 중 대파가 솟은 곳을 누르세요.", 4},
	{"암호 기억하기", "암호를 외우고 사라지면 순서대로 누르세요.", 4},
	{"번개 피하기", "번개가 치기 전에 안전한 칸으로 이동하세요.", 3},
	{"궤도 퍼즐", "별을 빈 고리에 겹친 뒤 고정하세요.", 3},
	{"고래 찾기", "화살표를 따라 고래가 숨은 빙하를 찾으세요.", 8},
	{"우편 요금 계산", "우표 두 장의 숫자를 더해 요금을 고르세요.", 3},
	{"열기 조절", "100도 전에 식히세요. 과열되면 2초간 정지!", 2},
	{"치즈 짝 맞추기", "같은 카드 두 장을 찾으세요. 세 쌍마다 새 판!", 6},
	{"대파국 주문", "재료를 왼쪽부터 넣고 완성을 누르세요.", 4},
}

// BossRound saves the puzzle seed and current inputs so a reload preserves
// the same board, remaining time and pending moves.
type BossRound struct {
	Practice                 bool
	TimeMS                   int64
	Seed                     uint32
	Turn, Step, Hits, Misses int
	Changed, Next, Flash     int64
	Message                  string
	// Timing game, root lane, and lightning shelter.
	LastWindow, Lane int
	Stretch          int64
	// Rotating star, hidden whale, furnace and face-down cards.
	Star, Low, High, LastGuess, Heat int
	Cards                            uint8
	First, Second                    int
	FlipUntil                        int64
}

func (r *BossRound) valid() bool {
	return r.Turn >= 0 && r.Step >= 0 && r.Step <= 4 && r.Lane >= 0 && r.Lane <= 3 && r.Star >= 0 && r.Star < 8 && r.Low >= 0 && r.Low <= 7 && r.High >= 0 && r.High <= 7 && r.Heat >= 0 && r.Heat <= 100 && r.First >= 0 && r.First <= 6 && r.Second >= 0 && r.Second <= 6 && r.Cards < 64
}
func (s *State) StartBoss(i int) bool {
	if !s.BossOpen(i) || s.L.Cleared(i) {
		return false
	}
	return s.startRound(i, false)
}
func (s *State) StartPractice(i int) bool { return s.startRound(i, true) }
func (s *State) startRound(i int, practice bool) bool {
	l := &s.L
	if i < 0 || i >= len(Rules) || l.Boss != 0 {
		return false
	}
	l.Boss = i + 1
	l.BossHP = 100
	l.Deadline = l.Now + BossDuration
	l.Result = 0
	l.Duel = BossRound{Practice: practice, Seed: rand.Uint32(), Changed: l.Now, High: 7}
	return true
}
func (l *Life) CancelRound() {
	if l.Boss == 0 {
		return
	}
	l.Boss = 0
	l.Result = 0
	l.BossHP = 0
	l.Duel = BossRound{}
	l.Deadline = 0
}
func (l *Life) ElapsedRound() int64 { return max(0, min(BossDuration, BossDuration+l.Now-l.Deadline)) }
func (s *State) BossDPS() float64 {
	e, l := &s.Mine, &s.L
	if l.Boss == 0 || l.Duel.Practice {
		return 0
	}
	level := e.Level(false) + e.Level(true)
	rate := .6 + .1*float64(level) + .21*float64(s.Clicks()) + .12*float64(l.Total[Evolution]) + float64(max(0, e.Region-l.Boss+1))
	// Retain the existing passive progression of the four boosted sites.
	if l.Boss%3 == 0 {
		rate *= 1.3
	}
	return rate
}
func (r *BossRound) digit(n, m int) int {
	x := r.Seed + uint32(n+1)*0x9e3779b9
	x = (x ^ (x >> 16)) * 0x7feb352d
	x = (x ^ (x >> 15)) * 0x846ca68b
	return int((x ^ (x >> 16)) % uint32(m))
}
func (l *Life) Needle() int {
	v := int(l.ElapsedRound()%1800) / 9
	if v > 100 {
		v = 200 - v
	}
	return v
}
func (r *BossRound) Pole(ahead int) int { return r.digit(r.Turn+ahead, 2) }
func (l *Life) Root() int {
	n := int(l.ElapsedRound() / 1100)
	// Alternate between even and odd holes to avoid invisible repeats.
	return l.Duel.digit(n, 2)*2 + (n+int(l.Duel.Seed%2))%2
}
func (r *BossRound) Length() int              { return 3 + min(1, r.Turn/2) }
func (r *BossRound) Digit(i int) int          { return r.digit(5*r.Turn+i, 4) }
func (r *BossRound) Revealing(now int64) bool { return now-r.Changed < 1600 }

const BoltMS int64 = 1500

func (r *BossRound) SafeLane(wave int) int {
	lane := r.digit(0, 3)
	for j := 0; j < wave; j++ {
		lane = (lane + 1 + r.digit(j+1, 2)) % 3
	}
	return lane
}
func (r *BossRound) RingGoal() int {
	// Each new target lies one to three steps from the last.
	g := 0
	for j := 0; j <= r.Turn%24; j++ {
		v := 1 + r.digit(2*j, 3)
		if r.digit(2*j+1, 2) == 0 {
			v = -v
		}
		g = (g + v + 8) % 8
	}
	return g
}
func (r *BossRound) WhaleSlot() int     { return r.digit(r.Turn, 8) }
func (r *BossRound) Stamps() (int, int) { return 1 + r.digit(3*r.Turn, 8), 1 + r.digit(3*r.Turn+1, 8) }
func (r *BossRound) Postage(i int) int {
	a, b := r.Stamps()
	j := (3 + i - r.digit(3*r.Turn+2, 3)) % 3
	if j == 0 {
		return a + b
	}
	if j == 1 {
		return a + b - 1 - r.digit(610+r.Turn, max(1, min(a+b-1, 3)))
	}
	return a + b + 1 + r.digit(90+r.Turn, 3)
}
func (r *BossRound) Card(i int) int {
	deck := [6]int{0, 1, 2, 0, 1, 2}
	for j := 5; j > 0; j-- {
		k := r.digit(6*r.Turn+j, j+1)
		deck[j], deck[k] = deck[k], deck[j]
	}
	return deck[i]
}
func (r *BossRound) Recipe(i int) int { return r.digit(r.Turn*5+i, 3) }
func (l *Life) flash(text string)     { l.Duel.Message = text; l.Duel.Flash = l.Now + 520 }
func (l *Life) miss(msg string, wait int64) {
	l.Duel.Misses++
	l.Duel.Next = l.Now + wait
	l.flash(msg)
}
func (s *State) score(power int) int {
	l := &s.L
	r := &l.Duel
	r.Hits++
	if l.Equipped > 0 && !r.Practice {
		power += l.GearPower(l.Equipped - 1)
	}
	l.BossHP -= float64(power)
	l.flash(fmt.Sprintf("성공!  -%d", power))
	return power
}
func (l *Life) nextPuzzle() { l.Duel.Turn++; l.Duel.Step = 0; l.Duel.Changed = l.Now }

// BossChoice is shared by the buttons and the keyboard handler. Block solved
// cards, eliminated guesses, and repeat strikes on the same moving target.
func (l *Life) BossChoice(key int) bool {
	r := &l.Duel
	id := l.Boss - 1
	if id < 0 || id >= len(Rules) || key < 0 || key >= Rules[id].Buttons || l.Now >= l.Deadline {
		return false
	}
	switch id {
	case Stone:
		return r.LastWindow != 1+int(l.ElapsedRound()/900)
	case Roots:
		return r.LastWindow != 1+int(l.ElapsedRound()/1100)
	case Vault:
		return !r.Revealing(l.Now)
	case Whale:
		return key >= r.Low && key <= r.High
	case Cheese:
		return r.Cards&(1<<key) == 0 && r.First != key+1 && r.Second == 0
	}
	return true
}

// BossInput receives the zero-based index of the visible control. Incorrect
// choices have a short recovery time, so indiscriminate tapping is ineffective.
func (s *State) BossInput(key int) bool {
	l := &s.L
	r := &l.Duel
	id := l.Boss - 1
	if !l.BossChoice(key) || l.Now < r.Next {
		return false
	}
	now := l.Now
	r.Next = now + 100
	switch id {
	case Stone:
		window := 1 + int(l.ElapsedRound()/900)
		r.LastWindow = window
		pos := l.Needle()
		if pos < 30 || pos > 70 {
			l.miss("압력을 맞춰요", 180)
		} else if pos >= 45 && pos <= 55 {
			power := s.score(20)
			l.flash(fmt.Sprintf("정중앙!  -%d", power))
		} else {
			s.score(12)
		}
	case Magnet:
		if key == r.Pole(0) {
			l.miss("반대 극이에요", 430)
		} else {
			s.score(7)
			l.nextPuzzle()
		}
	case Cake:
		if r.Stretch == 0 {
			r.Stretch = now + 1
			l.flash("늘어나는 중")
		} else {
			held := now - r.Stretch + 1
			r.Stretch = 0
			if held < 700 || held > 1300 {
				l.miss("다시 늘려요", 280)
			} else if held >= 900 && held <= 1100 {
				s.score(20)
			} else {
				s.score(14)
			}
		}
	case Roots:
		window := 1 + int(l.ElapsedRound()/1100)
		if key == l.Root() {
			r.LastWindow = window
			s.score(10)
		} else {
			l.miss("빈 구멍!", 360)
		}
	case Vault:
		if key != r.Digit(r.Step) {
			r.Step = 0
			r.Changed = now
			l.miss("다시 기억해요", 320)
		} else {
			r.Step++
			s.score(6)
			if r.Step == r.Length() {
				s.score(12)
				l.nextPuzzle()
			}
		}
	case Storm:
		r.Lane = key + 1
	case Orbit:
		switch key {
		case 0:
			r.Star = (r.Star + 7) % 8
		case 1:
			r.Star = (r.Star + 1) % 8
		case 2:
			if r.Star == r.RingGoal() {
				s.score(16)
				l.nextPuzzle()
			} else {
				l.miss("조금 더 돌려요", 320)
			}
		}
	case Whale:
		if key == r.WhaleSlot() {
			s.score(20)
			l.nextPuzzle()
			r.Low = 0
			r.High = 7
			r.LastGuess = 0
			r.Next = now + 320
		} else {
			r.LastGuess = key + 1
			if key < r.WhaleSlot() {
				r.Low = key + 1
				l.flash("오른쪽 →")
			} else {
				r.High = key - 1
				l.flash("← 왼쪽")
			}
		}
	case Parcel:
		a, b := r.Stamps()
		if r.Postage(key) == a+b {
			s.score(12)
			l.nextPuzzle()
		} else {
			l.miss("우표 값을 더해요", 500)
		}
	case Sun:
		if key == 1 {
			r.Heat = max(0, r.Heat-45)
			l.flash("냉각!")
			r.Next = now + 320
		} else if r.Heat+24 >= 100 {
			l.miss("과열! 2초 정지", 2000)
			r.Heat = 0
		} else {
			r.Heat += 24
			if r.Heat >= 65 {
				s.score(9)
			} else {
				s.score(4)
			}
			r.Next = now + 220
		}
	case Cheese:
		if r.First == 0 {
			r.First = key + 1
		} else {
			r.Second = key + 1
			r.FlipUntil = now + 540
			r.Next = r.FlipUntil
			if r.Card(r.First-1) == r.Card(key) {
				r.Cards |= 1<<(r.First-1) | 1<<key
				s.score(18)
			} else {
				l.miss("다른 그림!", 540)
			}
		}
	case Soup:
		if r.Step == r.Length() && key == 3 {
			s.score(20)
			l.nextPuzzle()
			r.Next = now + 220
		} else if r.Step < r.Length() && key == r.Recipe(r.Step) {
			r.Step++
			l.flash("재료 투입!")
		} else {
			r.Step = 0
			l.miss("처음부터 다시!", 380)
		}
	}
	s.finishRound()
	return true
}

func (s *State) advanceBoss(dt int64) {
	l := &s.L
	r := &l.Duel
	if l.Boss == 0 {
		return
	}
	start := l.Deadline - BossDuration
	before := max(start, l.Now-dt)
	end := min(l.Now, l.Deadline)
	l.BossHP -= s.BossDPS() * float64(max(int64(0), end-before)) / 1000
	switch l.Boss - 1 {
	case Cake:
		if r.Stretch > 0 && l.Now-r.Stretch+1 > 1300 {
			r.Stretch = 0
			l.miss("떡이 끊어졌어요", 200)
		}
	case Storm:
		for wave := (before - start) / BoltMS; wave < (end-start)/BoltMS && l.BossHP > 0; wave++ {
			if r.Lane == 1+r.SafeLane(int(wave)) {
				s.score(12)
			} else {
				l.miss("번개에 맞았어요", 50)
			}
		}
	case Cheese:
		if r.Second != 0 && l.Now >= r.FlipUntil {
			r.First = 0
			r.Second = 0
			r.FlipUntil = 0
			if r.Cards == 63 {
				l.nextPuzzle()
				r.Cards = 0
			}
		}
	}
	s.finishRound()
}
func (s *State) finishRound() {
	l := &s.L
	if l.Boss == 0 {
		return
	}
	if l.BossHP <= 0 {
		l.Duel.TimeMS = max(int64(1), l.ElapsedRound())
		i := l.Boss - 1
		if l.Duel.Practice {
			ms := l.Duel.TimeMS
			if l.PracticeBest[i] == 0 || l.PracticeBest[i] > ms {
				l.PracticeBest[i] = ms
			}
		} else if !l.Cleared(i) {
			l.Defeated |= 1 << i
			l.Parts += 10
			l.Eggs++
			l.Gear[i%6][2]++
			l.Add(Bosses, 1)
		}
		l.Result = l.Boss
		l.Boss = 0
		l.BossHP = 0
	} else if l.Now >= l.Deadline {
		l.Result = -l.Boss
		l.Boss = 0
	}
}
