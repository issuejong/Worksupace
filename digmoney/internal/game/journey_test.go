package game

import (
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"testing"
)

func TestClicker(t *testing.T) {
	s := New()
	s.excavate(At(99))
	check(t, !s.BuyClick(), s)
	s.excavate(At(100) - s.Work)
	check(t, s.BuyClick() && !s.BuyClick() && s.Money() == 20000, s)
	s.Advance(1000)
	check(t, s.Money() == 20050, s)
	s.PausedClick = true
	s.Advance(1000)
	check(t, s.Money() == 20050, s)
	s.PausedClick = false
	s.SavedAt = 1000
	report := s.Resume(5000)
	check(t, report.Earned == 50, s)
	s.excavate(At(500) - s.Work)
	check(t, s.BuyClick() && s.BuyClick() && !s.BuyClick(), s)
	check(t, s.Boost() && !s.Boost(), s)
	before := s.Money()
	s.Advance(13000)
	check(t, s.Money()-before == 37*100*3 && s.Burst() == 1 && !s.CanBoost(), s)
	s.Advance(47000)
	check(t, s.CanBoost(), s)
	for s.Buy(false) {
	}
	for s.Buy(true) {
	}
	s.excavate(Bottom)
	for s.Buy(false) {
	} // shopping closes at the entrance
	check(t, s.GoHome() && s.Depart() && s.Mine.Cash == float64(s.Money()), s)
}
func TestOldSave(t *testing.T) {
	for phase := range 3 {
		s := New()
		s.Rebirths = 2
		s.excavate(At(48))
		s.Resolve(0, false)
		if phase > 0 {
			s.excavate(Bottom)
		}
		if phase == 2 {
			s.GoHome()
		}
		s.Version = 1
		path := filepath.Join(t.TempDir(), "save.json")
		data, _ := json.Marshal(s)
		if err := os.WriteFile(path, data, 0600); err != nil {
			t.Fatal(err)
		}
		after, err := Load(path)
		s.Version = SaveVersion
		backup, readErr := os.ReadFile(path + ".v1.bak")
		if readErr != nil || string(data) != string(backup) {
			t.Fatal("missing save backup", readErr)
		}
		if err != nil || after != s {
			t.Fatal(phase, err)
		}
		if phase < 2 {
			continue
		}
		check(t, after.Depart() && after.Recover(0) && !after.Recover(0), after)
		for i := 1; i < 10; i++ {
			check(t, after.Recover(i), after)
		}
		check(t, after.Golden && after.Mult() == 2.5, after)
	}
}

func TestProgression(t *testing.T) {
	s := New()
	for i := range 4000 {
		if s.Done() {
			break
		}
		s.Advance(500)
		s.Dig()
		for j := range Items {
			s.Resolve(j, true)
		}
		if s.BuyClick() {
			t.Logf("clicker %d at %.1fs", s.Clicker, float64(i+1)/2)
		}
		for s.Buy(s.Tool > s.Helpers) {
		}
		if s.CanBoost() {
			s.Boost()
		}

	}
	check(t, s.Done() && s.Tool == 9 && s.Helpers == 9 && s.Clicker == 3 && s.GoHome() && s.Money() == 1070000 && s.Depart(), s)
	t.Logf("first act %.2f min", float64(s.TimeMS)/60000)
	path := filepath.Join(t.TempDir(), "save.json")
	e := &s.Mine
	total := 0
	prevSec := 0
	for range 14 {
		n := 0
		for !e.CanTravel() && n < 400000 {
			for e.Tickets() > 0 {
				ok := false
				for _, j := range []int{0, 3, 6, 1, 4, 7, 2, 5, 8} {
					if e.Train(j) {
						ok = true
						break
					}
				}
				if !ok {
					break
				}
			}
			for s.BuyClick() {
			}
			for e.Upgrade(e.Drill > e.Plant) {
			}
			s.Advance(1000)
			s.Dig()
			s.Dig()
			n++
		}
		if n <= prevSec {
			t.Fatal("non-increasing chapter time", n, prevSec)
		}
		prevSec = n
		total += n
		t.Logf("%s %.1fm total %.2fh, click %d, levels %d %d", e.Site().Name, float64(n)/60, float64(total)/3600, s.Clicker, e.Drill, e.Plant)
		check(t, e.OrdersDone() == 5 && e.Level(true) == 10 && e.Level(false) == 10, s)
		before := e.Cash - e.Deed()
		tap, _ := s.Rates()
		check(t, e.Travel() && !e.Travel() && math.Abs(e.Cash*10-before) < .01, s)
		after, _ := s.Rates()
		check(t, after*10 >= tap, s)
		if e.Region == 12 && (total < 14*3600 || total > 24*3600) {
			t.Fatal("late game timing", total)
		}
		if err := s.Save(path, 123); err != nil {
			t.Fatal(err)
		}
		reread, err := Load(path)
		if err != nil || s != reread {
			t.Fatal(err)
		}
	}
	check(t, s.Clicker == MaxClick && e.Finds() == 24, s)
}
func TestIdleJourney(t *testing.T) {
	s := New()
	s.excavate(Bottom)
	s.GoHome()
	s.Depart()
	s.SavedAt = 500
	e := &s.Mine
	check(t, !e.Travel() && e.Train(2) && e.Train(2) && e.Train(0) && !e.Train(3), s)
	check(t, e.AwayPct() == 44, s)
	other := s
	a := s.Resume(500 + 9*3600000)
	b := other.Resume(500 + 8*3600000)
	check(t, a == b && a.Orders == 5 && s.Resume(500+9*3600000) == (Away{}) && e.CanTravel(), s)
	check(t, e.Travel() && e.Training[2] == 2 && e.Tickets() == 5, s)
}

func TestSurveyAndPerks(t *testing.T) {
	s := New()
	s.excavate(Bottom)
	s.GoHome()
	s.Depart()
	e := &s.Mine
	path := filepath.Join(t.TempDir(), "save.json")
	// Target 15, one probe at (0,0). Closing or reloading must keep the clue.
	e.Survey = Survey{Target: 15, Probes: 1}
	check(t, !s.Probe(0) && s.Probe(3) && e.Survey.Distance(0) == 5 && e.Survey.Distance(3) == 4, s)
	if err := s.Save(path, 1); err != nil {
		t.Fatal(err)
	}
	before := s
	var err error
	s, err = Load(path)
	if err != nil || s != before {
		t.Fatal(err)
	}
	check(t, s.Probe(14) && !s.Probe(14) && e.Survey.Won() && e.Badges == 1 && e.Tickets() == 4, s)
	check(t, e.Survey.Prize == 5400000 && e.Cash == before.Mine.Cash+e.Survey.Prize && !e.Rescan(), s)
	s.Advance(180000)
	check(t, e.Rescan() && !e.Rescan(), s)
	e.Survey = Survey{Target: 1, Probes: 2}
	check(t, s.Probe(0) && e.Tickets() == 4+e.OrdersDone(), s)
	for i := range len(Sites) {
		if i >= 1 && s.BoostSeconds() != 16 {
			t.Fatal("missing boost perk")
		}
		if i >= 8 && e.AwayHours() != 12 {
			t.Fatal("missing away perk")
		}
		if i >= 10 && s.BoostFactor() != 4 {
			t.Fatal("missing multiplier")
		}
		s.collect(float64(e.Site().Quota))
		check(t, e.Travel() && e.Survey == (Survey{}), s)
	}
	check(t, e.Tickets() == 72 && e.AwayPct() == 50 && s.Boost() && s.BoostMS == 16000 && s.Cooldown == 45000, s)
	n := s
	n.Resume(n.SavedAt + 20*3600000)
	s.Resume(s.SavedAt + 12*3600000)
	check(t, s.Mine.Cash == n.Mine.Cash, s)
}

func TestSurveyLose(t *testing.T) {
	s := New()
	s.excavate(Bottom)
	s.GoHome()
	s.Depart()
	s.Mine.Survey = Survey{Target: 16, Probes: 1}
	check(t, s.Probe(1) && s.Probe(2) && s.Probe(3) && !s.Probe(15) && !s.Mine.Survey.Won(), s)
	check(t, s.Mine.Sales == 0 && s.Mine.Survey.Wait == 180000, s)
}
