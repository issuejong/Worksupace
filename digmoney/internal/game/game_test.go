package game

import (
	"math"
	"os"
	"path/filepath"
	"testing"
)

func check(t *testing.T, cond bool, s State) {
	t.Helper()
	if !cond || !s.valid() {
		t.Fatalf("unexpected state: %+v, depth %.6f, money %d", s, s.Depth(), s.Money())
	}
}
func TestOpening(t *testing.T) {
	s := New()
	s.Dig()
	check(t, s.Money() == 10 && s.Depth() == .1 && !s.Buy(false), s)
	for range 19 {
		s.Dig()
	}
	check(t, s.Money() == 200 && s.Depth() == 2, s)
	check(t, s.Buy(false) && !s.Buy(false) && s.Money() == 0, s)
	for range 15 {
		s.Dig()
	}
	check(t, s.Depth() == 5 && s.Pending == 1 && s.Money() == 300, s)
	other := s
	check(t, other.Resolve(0, false) && !other.Resolve(0, true) && other.Money() == 500 && other.Mult() == 1, other)
	check(t, s.Resolve(0, true) && !s.Resolve(0, false) && !s.Resolve(0, true) && s.Mult() == 1.05, s)
	s.Dig()
	check(t, s.Money() == 321, s)
	s = New()
	for range 80 {
		s.Dig()
	}
	check(t, s.Buy(true) && !s.Buy(true) && s.Tool == 0 && s.Money() == 0, s)
}
func TestBoundary(t *testing.T) {
	s := New()
	s.excavate(199 * Unit)
	before := s.Money()
	s.excavate(2 * Unit)
	check(t, s.Money()-before == 30 && math.Abs(s.Depth()-20-1.0/30) < 1e-6 && s.Zone() == 1 && s.Pending == 3, s)
	s.excavate(2 * Bottom)
	check(t, s.Money() == 80350000 && s.Pending == All && s.Done() && !s.Buy(true) && !s.Buy(false), s)
}
func TestAway(t *testing.T) {
	s := New()
	s.excavate(At(10))
	check(t, s.Resume(60000) == (Away{}) && s.Money() == 1000, s)
	s.Resolve(0, true)
	s.Buy(false)
	s.Buy(true)
	report := s.Resume(120000)
	check(t, report.Earned == 315 && math.Abs(report.Distance-3.15) < 1e-6 && s.UsedAway, s)
	path := filepath.Join(t.TempDir(), "save")
	if err := s.Save(path, 120000); err != nil {
		t.Fatal(err)
	}
	s, err := Load(path)
	if err != nil {
		t.Fatal(err)
	}
	check(t, s.Resume(100000) == (Away{}) && s.Resume(120000) == (Away{}) && s.Money() == 315, s)
	report = s.Resume(720000)
	check(t, s.Depth() == 20 && s.Money() == 1000 && s.Pending == 2 && report.Found == 1, s)
	s.excavate(At(600) - s.Work)
	s.Resume(99999999)
	check(t, s.Depth() == 604.2, s)
	s.excavate(Bottom)
	check(t, s.BestMS == 0, s)
}
func TestFullRuns(t *testing.T) {
	s := New()
	path := filepath.Join(t.TempDir(), "game.json")
	for run := range 4 {
		s = New()
		s.Rebirths = run
		if run > 0 {
			s.Seen = All
			s.Returned = All
			s.Golden = true
		}
		elapsed := 0
		for !s.Done() && elapsed < 4000 {
			s.Advance(500)
			s.Dig()
			elapsed++
			for i := range Items {
				s.Resolve(i, true)
			}
			for s.Buy(s.Tool > s.Helpers) {
			}
		}
		t.Logf("run %d, %.1fs", run+1, float64(elapsed)/2)
		if run == 0 && (elapsed < 2600 || elapsed > 2900) {
			t.Fatal("first-run timing")
		}
		check(t, s.Done() && s.Returned == All && s.Tool == 9 && s.Helpers == 9 && s.Spent == 56950000 && s.Mined/Unit == 80350000 && s.BestMS > 0, s)
		if run > 0 {
			check(t, s.Rewarded == All && s.Tips == 13977600 && s.Given == 0, s)
		}
		check(t, s.GoHome() && !s.GoHome() && s.Money() == 3400000+s.Tips && s.Golden, s)
		check(t, s.Depart() && !s.Depart() && s.Mult() == min(3, 1.5+.5*float64(run)), s)
		if err := s.Save(path, 5000); err != nil {
			t.Fatal(err)
		}
		copy, err := Load(path)
		if err != nil || copy != s {
			t.Fatal("reload", err)
		}
	}
}
func TestSaveRefusesInvalid(t *testing.T) {
	p := filepath.Join(t.TempDir(), "save")
	s := New()
	s.Dig()
	if err := s.Save(p, 100); err != nil {
		t.Fatal(err)
	}
	s.Tool = 999
	if s.Save(p, 200) == nil {
		t.Fatal("accepted invalid state")
	}
	prior, err := Load(p)
	if err != nil || prior.Tool != 0 || prior.SavedAt != 100 {
		t.Fatal("failed to preserve save")
	}
	if err = os.WriteFile(p, []byte("{"), 0600); err != nil {
		t.Fatal(err)
	}
	if _, err = Load(p); err == nil {
		t.Fatal("expected corruption error")
	}
}
