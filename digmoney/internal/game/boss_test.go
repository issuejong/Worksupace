package game

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"testing"
)

// Pick an action every 300 ms. Wait for the needle, stretching dough, and
// the vault's reveal instead of issuing a continuous stream of presses.
func solveRound(t *testing.T, s *State, id int) {
	t.Helper()
	l := &s.L
	r := &l.Duel
	start := l.Now
	for ms := int64(50); ms <= BossDuration && l.Boss != 0; ms += 50 {
		s.TickLife(start+ms, false)
		if l.Boss == 0 || l.Now < r.Next {
			continue
		}
		if id == Stone {
			if ms%900 == 450 {
				s.BossInput(0)
			}
			continue
		}
		if ms%300 != 0 {
			continue
		}
		switch id {
		case Magnet:
			s.BossInput(1 - r.Pole(0))
		case Cake:
			if r.Stretch == 0 || l.Now-r.Stretch+1 >= 900 {
				s.BossInput(0)
			}
		case Roots:
			s.BossInput(l.Root())
		case Vault:
			if !r.Revealing(l.Now) {
				s.BossInput(r.Digit(r.Step))
			}
		case Storm:
			s.BossInput(r.SafeLane(int(ms / BoltMS)))
		case Orbit:
			delta := (r.RingGoal() - r.Star + 8) % 8
			switch {
			case delta == 0:
				s.BossInput(2)
			case delta < 4:
				s.BossInput(1)
			default:
				s.BossInput(0)
			}
		case Whale:
			s.BossInput((r.Low + r.High) / 2)
		case Parcel:
			a, b := r.Stamps()
			for j := range 3 {
				if r.Postage(j) == a+b {
					s.BossInput(j)
					break
				}
			}
		case Sun:
			if r.Heat >= 76 {
				s.BossInput(1)
			} else {
				s.BossInput(0)
			}
		case Cheese:
			for j := range 6 {
				if r.Cards&(1<<j) != 0 || r.First == j+1 {
					continue
				}
				if r.First == 0 || r.Card(j) == r.Card(r.First-1) {
					s.BossInput(j)
					break
				}
			}
		case Soup:
			if r.Step == r.Length() {
				s.BossInput(3)
			} else {
				s.BossInput(r.Recipe(r.Step))
			}
		}
	}
	if l.Result != id+1 || l.Boss != 0 || r.Misses != 0 || r.TimeMS <= 0 || r.TimeMS > BossDuration {
		t.Fatalf("result %d, HP %.1f, round %+v", l.Result, l.BossHP, r)
	}
}

func TestAllBossGames(t *testing.T) {
	for id, rule := range Rules {
		t.Run(rule.Game, func(t *testing.T) {
			s := New()
			s.TickLife(day1, false)
			var best int64
			for seed := range 24 {
				if s.StartBoss(id) || !s.StartPractice(id) || s.StartPractice(0) || s.BossDPS() != 0 {
					t.Fatal("practice eligibility")
				}
				s.L.Duel.Seed = uint32(seed)
				solveRound(t, &s, id)
				l := &s.L
				if best == 0 || best > l.Duel.TimeMS {
					best = l.Duel.TimeMS
				}
				if l.PracticeBest[id] != best || l.Defeated != 0 || l.Total[Bosses] != 0 || l.Eggs != 0 || l.Parts != 0 || !s.valid() {
					t.Fatal("invalid practice record or reward")
				}
			}
			if !s.StartPractice(id) {
				t.Fatal("retry")
			}
			s.TickLife(s.L.Now+48*3600000, true)
			if s.L.Result != -(id+1) || s.L.PracticeBest[id] != best || s.BossInput(0) {
				t.Fatal("timeout")
			}
		})
	}
}

func TestBossFirstClearOnly(t *testing.T) {
	s := mineGame(t)
	s.collect(650000000)
	l := &s.L
	eggs, parts, gear := l.Eggs, l.Parts, l.Gear[0][2]
	if !s.StartBoss(Stone) || s.BossDPS() <= 0 {
		t.Fatal("missing passive damage")
	}
	solveRound(t, &s, Stone)
	if !l.Cleared(Stone) || l.PracticeBest[Stone] != 0 || s.StartBoss(Stone) || !s.StartPractice(Stone) || !s.valid() {
		t.Fatal("clear state")
	}
	solveRound(t, &s, Stone)
	if l.Eggs != eggs+1 || l.Parts != parts+10 || l.Gear[0][2] != gear+1 || l.Total[Bosses] != 1 || l.PracticeBest[Stone] == 0 {
		t.Fatal("incorrect first-clear rewards")
	}
}

func TestBossPenalties(t *testing.T) {
	s := New()
	s.TickLife(day1, false)
	l := &s.L
	s.StartPractice(Stone)
	s.BossInput(0)
	s.TickLife(day1+450, false)
	if s.BossInput(0) || l.BossHP != 100 || l.Duel.Misses != 1 {
		t.Fatal("extra strike")
	}
	l.CancelRound()
	s.StartPractice(Vault)
	if s.BossInput(0) {
		t.Fatal("input while showing code")
	}
	s.TickLife(l.Now+1700, false)
	s.BossInput((l.Duel.Digit(0) + 1) % 4)
	if l.Duel.Misses != 1 || !l.Duel.Revealing(l.Now) {
		t.Fatal("code not reset")
	}
	l.CancelRound()
	s.StartPractice(Sun)
	for range 5 {
		s.TickLife(l.Now+250, false)
		s.BossInput(0)
	}
	if l.Duel.Heat != 0 || l.Duel.Misses != 1 || l.Duel.Next-l.Now != 2000 || s.BossInput(1) {
		t.Fatal("overheat")
	}
	l.CancelRound()
	if l.Result != 0 || l.Boss != 0 || l.PracticeBest[Sun] != 0 {
		t.Fatal("cancel")
	}
}

func TestBossSaveResume(t *testing.T) {
	path := filepath.Join(t.TempDir(), "save.json")
	s := New()
	s.TickLife(day1, false)
	s.StartPractice(Cheese)
	s.BossInput(2)
	if err := s.Save(path, day1); err != nil {
		t.Fatal(err)
	}
	copy, err := Load(path)
	if err != nil || copy != s {
		t.Fatal("card or deck lost", err)
	}
	copy.Resume(day1 + 400)
	if copy.L.Duel.First != 3 || copy.L.ElapsedRound() != 400 {
		t.Fatal("card game did not resume")
	}
	copy.Resume(day1 + 21000)
	if copy.L.Result != -(Cheese + 1) {
		t.Fatal("clock paused on reload")
	}
}

func TestUpgradeV3Boss(t *testing.T) {
	s := mineGame(t)
	s.collect(650000000)
	s.StartBoss(Stone)
	s.L.Parts = 51
	s.Version = 3
	s.L.Duel = BossRound{}
	raw, err := json.Marshal(s)
	if err != nil {
		t.Fatal(err)
	}
	path := filepath.Join(t.TempDir(), "save.json")
	if err = os.WriteFile(path, raw, 0600); err != nil {
		t.Fatal(err)
	}
	next, err := Load(path)
	if err != nil {
		t.Fatal(err)
	}
	s.Version = SaveVersion
	s.L.Duel = BossRound{High: 7, Changed: day1}
	if next != s {
		t.Fatal("v3 progression changed")
	}
	backup, err := os.ReadFile(path + ".v3.bak")
	if err != nil || !bytes.Equal(backup, raw) {
		t.Fatal("v3 backup", err)
	}
	solveRound(t, &next, Stone)
}
