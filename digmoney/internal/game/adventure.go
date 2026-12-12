package game

import (
	"fmt"
	"math/rand/v2"
)

var Encounters = [...]string{"숨겨진 금고", "석유 발견", "고대 유적", "지하 온천", "외계인 상인", "공룡 알", "지하 중고시장", "황금 대파"}
var EncounterTips = [...]string{
	"한 자리 암호를 맞히면 60초분의 보상을 받아요.",
	"2분 동안 손으로 파는 한 삽 수입 2배",
	"잊힌 유적에서 희귀 등급 장비를 얻어요.",
	"2분 동안 동료와 설비의 생산 속도 2배",
	"부품 1개를 고급 장비 하나와 교환해요.",
	"원하는 펫을 부화시킬 수 있는 알과 먹이 3개",
	"3분 동안 광산 장비와 설비 강화 비용 30% 할인",
	"한 삽 수입 영구 +1% (최대 10개), 이후 부품 10개",
}

func (l *Life) FindEvent() {
	if l.Pending() >= 24 {
		return
	}
	k := rand.IntN(100)
	i := 0
	switch {
	case k < 2:
		i = 7
	case k < 10:
		i = 2
	default:
		i = []int{0, 1, 3, 4, 5, 6}[rand.IntN(6)]
	}
	l.Events[i]++
	if i == 0 && l.Events[0] == 1 {
		l.Code = rand.IntN(10)
	}
}
func (s *State) ResolveEvent(i int) (string, bool) {
	l := &s.L
	if i < 0 || i >= len(l.Events) || l.Events[i] == 0 {
		return "아직 발견하지 못했어요.", false
	}
	note := Encounters[i] + " 완료"
	switch i {
	case 0:
		if l.Guess < l.Code {
			return "더 큰 숫자예요!", false
		}
		if l.Guess > l.Code {
			return "더 작은 숫자예요!", false
		}
		l.Code = rand.IntN(10)
		l.Guess = 0
		s.Pay(s.Reward(60))
		note = "금고 개방! 채굴 보너스 획득"
	case 1:
		l.RichUntil = max(l.RichUntil, l.Now) + 120000
	case 2:
		j := rand.IntN(6)
		l.Gear[j][2]++
		note = "희귀 " + GearNames[j] + " 획득!"
	case 3:
		l.SpaUntil = max(l.SpaUntil, l.Now) + 120000
	case 4:
		if l.Parts < 1 {
			return "부품 1개가 필요해요.", false
		}
		l.Parts--
		note = "고급 " + GearNames[l.OpenAlien()] + " 획득!"
	case 5:
		l.Eggs++
		l.Food += 3
	case 6:
		if !s.Mine.Active {
			return "맨틀 사우나에서 사용하세요.", false
		}
		l.SaleUntil = max(l.SaleUntil, l.Now) + 180000
	case 7:
		if l.Leeks == 10 {
			l.Parts += 10
		} else {
			l.Leeks++
		}
	}
	l.Add(Discoveries, 1)
	l.Events[i]--
	return note, true
}

var BossNames = [...]string{"불멸의 맥반석", "자석 발전기", "초대형 찹쌀떡", "거대 대파 뿌리", "혜성 금고", "천둥 구름", "거대 얼음 고리", "얼음 고래", "반송된 소포", "태양 흑점", "은하 치즈", "무한 리필 대파국"}

func (l *Life) Cleared(i int) bool { return l.Defeated&(1<<i) != 0 }
func (s *State) BossOpen(i int) bool {
	e := &s.Mine
	return i >= 0 && i < len(Sites) && e.Active && (i < e.Region || i == e.Region && e.OrdersDone() >= 4)
}
func (s *State) StartBoss(i int) bool {
	l := &s.L
	if !s.BossOpen(i) || l.Boss > 0 || l.Cleared(i) {
		return false
	}
	l.Boss = i + 1
	l.BossHP = 100
	l.Deadline = l.Now + 20000
	l.Result = 0
	return true
}
func (s *State) BossDPS() float64 {
	e := &s.Mine
	l := &s.L
	level := e.Level(false) + e.Level(true)
	return .6 + .1*float64(level) + .21*float64(s.Clicks()) + .12*float64(l.Total[Evolution]) + float64(max(0, e.Region-l.Boss+1))
}
func (s *State) HitBoss() bool {
	l := &s.L
	if l.Boss == 0 || l.Now >= l.Deadline {
		return false
	}
	power := 1.6
	if l.Equipped > 0 {
		power += .2 * float64(l.GearPower(l.Equipped-1))
	}
	if l.Boss%3 == 1 && l.Seconds(l.Deadline)%4 == 0 {
		power *= 3
	}
	if l.Boss%3 == 2 && l.BossHP < 50 {
		power *= 2
	}
	l.BossHP -= power
	s.advanceBoss(0)
	return true
}

func (s *State) advanceBoss(dt int64) {
	l := &s.L
	if l.Boss == 0 {
		return
	}
	ms := max(int64(0), min(l.Now, l.Deadline)-(l.Now-dt))
	rate := s.BossDPS()
	if l.Boss%3 == 0 {
		rate *= 1.3
	}
	l.BossHP -= rate * float64(ms) / 1000
	if l.BossHP <= 0 {
		i := l.Boss - 1
		l.Defeated |= 1 << i
		l.Parts += 10
		l.Eggs++
		l.Gear[i%6][2]++
		l.Add(Bosses, 1)
		l.Result = l.Boss
		l.Boss = 0
		l.BossHP = 0
	} else if l.Now >= l.Deadline {
		l.Result = -l.Boss
		l.Boss = 0
	}
}

var Caves = [...]string{"잃어버린 대파 정원", "달토끼의 비밀 창고", "뒤집힌 은하수"}
var CaveHints = [...]string{"분실물 5종 반환", "광산 2곳 인수와 펫 부화", "보스 5종 돌파"}

func (s *State) CaveOpen(i int) bool {
	switch i {
	case 0:
		return Count(s.Returned) >= 5
	case 1:
		return s.Mine.Region >= 2 && s.L.Pet > 0
	case 2:
		return Count(s.L.Defeated) >= 5
	}
	return false
}
func (s *State) SearchCave(i, rock int) string {
	l := &s.L
	if !s.CaveOpen(i) || rock < 0 || rock >= 5 || l.Hidden[i]&(1<<rock) != 0 {
		return "이미 발굴한 광맥이에요."
	}
	cost := 1 + i
	if l.Parts < cost {
		return fmt.Sprintf("탐사에 부품 %d개가 필요해요.", cost)
	}
	l.Parts -= cost
	l.Hidden[i] |= 1 << rock
	l.Add(Gems, 1)
	l.Food += 2
	s.Pay(s.Reward(20))
	if Count(l.Hidden[i]) == 5 {
		l.Gear[i*2][3]++
		return "비밀 유물 완성! 영웅 " + GearNames[i*2] + " 획득"
	}
	return "별조각 발견! 한 삽 +0.5% · 먹이 +2"
}
