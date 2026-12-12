package game

import (
	"math/rand/v2"
)

// Prospectors get four probes and the Manhattan distance left by each one.
// Keep a live board across saves so closing the dialog never rerolls a clue.
type Survey struct {
	Target int // 1..16, zero until the first probe
	Probes uint16
	Wait   int64
	Prize  float64
}

func (p Survey) Distance(i int) int {
	delta := func(n int) int {
		if n < 0 {
			return -n
		}
		return n
	}
	return delta((p.Target-1)/4-i/4) + delta((p.Target-1)%4-i%4)
}
func (p Survey) Won() bool  { return p.Target > 0 && p.Probes&(1<<(p.Target-1)) != 0 }
func (p Survey) Over() bool { return p.Won() || Count(p.Probes) == 4 }
func (p Survey) valid() bool {
	return p.Target >= 0 && p.Target <= 16 && Count(p.Probes) <= 4 && (p.Target == 0) == (p.Probes == 0) && p.Wait >= 0 && p.Wait <= 180000 && p.Prize >= 0
}
func (s *State) Probe(i int) bool {
	e := &s.Mine
	p := &e.Survey
	if !e.Active || i < 0 || i >= 16 || p.Over() || p.Probes&(1<<i) != 0 {
		return false
	}
	if p.Target == 0 {
		p.Target = 1 + rand.IntN(16)
	}
	p.Probes |= 1 << i
	if p.Over() {
		p.Wait = 180000
		if e.Region >= 7 {
			p.Wait = 120000
		}
		if p.Won() {
			_, auto := s.Rates()
			p.Prize = min(auto*float64(e.SurveySeconds()), float64(e.Site().Quota)*.08)
			s.collect(p.Prize)
			if e.Region < len(Sites) {
				e.Badges |= 1 << e.Region
			}
		}
	}
	return true
}
func (e *Expedition) Rescan() bool {
	if !e.Active || !e.Survey.Over() || e.Survey.Wait > 0 {
		return false
	}
	e.Survey = Survey{}
	return true
}
