package game

// Each acquired location opens a permanent benefit. The outer clusters
// keep awarding base income and training contracts after these twelve.
var Perks = [...]string{
	"황금맥 지속 시간 12초 → 16초",
	"오토클리커 수입 +15%",
	"광맥 탐사 보상 90초 → 120초",
	"동료 훈련권 3장 추가",
	"장비와 설비 강화 비용 10% 할인",
	"황금맥 충전 시간 60초 → 45초",
	"광맥 탐사 대기 3분 → 2분",
	"오프라인 채굴 한도 8시간 → 12시간",
	"오프라인 수입률 +10%p",
	"황금맥 배율 3배 → 4배",
	"한 삽 수입 +15%",
	"외곽 성단 개방 · 훈련권 5장 추가",
}

func (e *Expedition) Perk() string {
	if e.Region >= len(Perks) {
		return "다음 외곽 성단으로 항로 연장"
	}
	return Perks[e.Region]
}
func (e *Expedition) AwayHours() int {
	if e.Region >= 8 {
		return 12
	}
	return 8
}
func (e *Expedition) SurveySeconds() int {
	if e.Region >= 3 {
		return 120
	}
	return 90
}
func (e *Expedition) AwayPct() int {
	pct := 40 + 2*e.Skill(2)
	if e.Region >= 9 {
		pct += 10
	}
	return min(pct, 100)
}
func (s *State) BoostFactor() int64 {
	if s.Mine.Region >= 10 {
		return 4
	}
	return 3
}
func (s *State) BoostSeconds() int64 {
	if s.Mine.Region >= 1 {
		return 16 + int64(s.L.PetPower(4))
	}
	return 12 + int64(s.L.PetPower(4))
}
