package game

import (
	"encoding/json"
	"math"
	"os"
	"path/filepath"
	"testing"
)

const day1 int64 = 1789000000000

func mineGame(t *testing.T) State {
	t.Helper()
	s := New()
	s.excavate(Bottom)
	for i := range Items {
		s.Resolve(i, true)
	}
	check(t, s.GoHome() && s.Depart(), s)
	s.SavedAt = day1
	s.Resume(day1)
	return s
}
func TestLeekReserve(t *testing.T) {
	s := New()
	s.excavate(At(990))
	s.Resume(day1)
	check(t, s.Invest(0) && s.Move() && s.Decorate(0, 1) && !s.Decorate(1, 1), s)
	check(t, s.Spend(s.Budget()) && !s.Spend(1), s)
	check(t, s.BuyMany(false, 10) == 9 && s.BuyMany(true, 100) == 9, s)
	for range 3 {
		check(t, s.BuyClick(), s)
	}
	s.excavate(Bottom)
	check(t, s.GoHome() && s.Money() == 0 && s.Depart(), s)
}
func TestPropertiesAndTrade(t *testing.T) {
	s := mineGame(t)
	l := &s.L
	s.collect(5e11)
	p, q := s.Rates()
	sales := s.Mine.Sales
	for range 3 {
		check(t, s.Invest(0), s)
	}
	check(t, !s.Invest(0) && l.Rent() > 0, s)
	_, after := s.Rates()
	if after <= q {
		t.Fatal("no rent")
	}
	first := s.Value(0)
	l.Now += 7200000
	check(t, s.Value(0) > first && s.SellProperty(0) && !s.SellProperty(0) && s.Mine.Sales == sales, s)
	for i := range 4 {
		check(t, s.Decorate(i, i+1), s)
	}
	check(t, s.Decorate(0, 4) && l.Placed == [4]int{4, 2, 3, 1} && s.Move(), s)
	next, _ := s.Rates()
	if next <= p {
		t.Fatal("no home bonus")
	}
	l.Ore[l.Hot()] = 10
	l.AutoSell = 3
	cash := s.Cash()
	price := s.Quote(l.Hot())
	s.Liquidate()
	check(t, l.Stock() == 0 && s.Cash()-cash == price*10 && l.Total[Traded] == 10, s)
	n := l.Hot()
	l.Now += 180000
	check(t, n != l.Hot() && l.PricePct(n) < 230, s)
	old, worth := s.Income(), s.Worth()
	cost := s.Mine.Deed()
	check(t, s.Travel() && s.Income()*10 == old && math.Abs(s.Worth()*10+cost-worth) < .01, s)
}
func TestDispatchPetAndForge(t *testing.T) {
	s := mineGame(t)
	l := &s.L
	l.Parts = 800
	l.Food = 90
	l.Eggs = 6
	check(t, s.Evolve(0) && s.Evolve(0) && !s.Evolve(0), s)
	check(t, s.Send(0, 0) && !s.Send(1, 2) && l.Arrive-day1 == 240000 && !s.CollectTrip(), s)
	check(t, l.Incubate(0) && !l.Incubate(2) && !l.Hatch(), s)
	path := filepath.Join(t.TempDir(), "save.json")
	if err := s.Save(path, day1); err != nil {
		t.Fatal(err)
	}
	loaded, err := Load(path)
	if err != nil || loaded != s {
		t.Fatal("timer persistence", err)
	}
	s = loaded
	s.Resume(day1 + 240000)
	check(t, s.CollectTrip() && !s.CollectTrip() && l.Hatch() && !l.Hatch(), s)
	for i := range 6 {
		if i > 0 {
			check(t, l.Incubate(i), s)
			s.Resume(l.HatchAt)
			check(t, l.Hatch(), s)
		}
		for range 10 {
			check(t, l.Feed(i), s)
		}
		check(t, l.PetPower(i) == 3, s)
		for range 32 {
			check(t, l.Craft(i), s)
		}
		check(t, l.Fuse(i) == 31 && l.Fuse(i) == 0 && l.Grade(i) == 5, s)
	}
	l.Equipped = 5
	check(t, s.Boost() && s.Cooldown == 48000, s)
	l.Equipped = 4
	check(t, s.AwayRate() > .54, s)
	check(t, l.Total[Fed] == 60 && l.Total[Trips] == 1, s)
}
func TestOfflineLootAndDaily(t *testing.T) {
	s := mineGame(t)
	l := &s.L
	check(t, l.CheckIn() && !l.CheckIn(), s)
	for j := range 3 {
		task := Tasks[l.Task(j)]
		l.Add(task.Topic, task.Goal)
		check(t, l.Redeem(j) && !l.Redeem(j), s)
	}
	check(t, l.Daily == 7, s)
	s.Resume(day1 + 24*3600000)
	check(t, l.Pending() == 24 && l.Stock() == l.Capacity() && l.Daily == 0 && l.CheckIn(), s)
	before := s
	s.Resume(day1 + 24*3600000)
	if s != before {
		t.Fatal("duplicate settlement")
	}
	for i := 2; i < 30; i++ {
		s.TickLife(day1+int64(i)*86400000, true)
		parts := l.Parts
		special := l.BonusDay()
		check(t, l.CheckIn() && !l.CheckIn() && l.Parts-parts == 5+special*2, s)
	}
	check(t, l.Total[Attends] == 30, s)
}
func TestBossAndCaves(t *testing.T) {
	s := mineGame(t)
	l := &s.L
	check(t, !s.StartBoss(0), s)
	s.collect(650000000)
	check(t, s.StartBoss(0), s)
	s.TickLife(day1+20001, false)
	check(t, l.Result == -1 && !l.Cleared(0) && l.Boss == 0 && s.StartBoss(0), s)
	for j := range 5 {
		s.TickLife(l.Deadline-BossDuration+450+int64(j)*900, false)
		s.BossInput(0)
	}
	check(t, l.Cleared(0) && !s.StartBoss(0) && s.Travel(), s)
	for j := 1; j < 12; j++ {
		s.collect(float64(s.Mine.Site().Quota))
		s.Mine.Plant = j*10 + 10
		s.Mine.Drill = j*10 + 10
		for i := range 9 {
			l.Parts += 30
			s.Evolve(i)
			s.Evolve(i)
		}
		s.Clicker = 9
		check(t, s.StartBoss(j), s)
		s.TickLife(l.Now+20001, false)
		check(t, l.Cleared(j) && !s.StartBoss(j) && s.Travel(), s)
	}
	check(t, l.Total[Bosses] == 12 && l.Incubate(1), s)
	s.TickLife(l.HatchAt, false)
	l.Hatch()
	for i := range Caves {
		check(t, s.CaveOpen(i), s)
		for k := range 5 {
			s.SearchCave(i, k)
			s.SearchCave(i, k)
		}
	}
	check(t, l.Total[Gems] == 15 && s.Rank(Gems) == 10, s)
}
func TestEventsAutomationAndCombos(t *testing.T) {
	s := mineGame(t)
	l := &s.L
	l.Parts = 10
	for j := range l.Events {
		l.Events[j] = 1
	}
	l.Code = 8
	if _, ok := s.ResolveEvent(0); ok {
		t.Fatal("opened wrong code")
	}
	l.Guess = 8
	for i := range Encounters {
		_, ok := s.ResolveEvent(i)
		_, duplicate := s.ResolveEvent(i)
		check(t, ok && !duplicate, s)
	}
	check(t, l.Pending() == 0 && l.Total[Discoveries] == 8 && s.Hand() > 2 && s.Idle() == 2, s)
	cost := s.Mine.Price(false)
	cash := s.Cash()
	check(t, s.BuyMany(false, 1) == 1 && math.Abs(cash-s.Cash()-cost*.7) < .001, s)
	s.TickLife(l.Now+200000, false)
	check(t, s.Hand() < 2 && s.Idle() == 1 && s.UpgradePrice(false) == s.Mine.Price(false), s)
	s.Mine.Cash = 1e12
	l.Auto = 3
	check(t, s.Automate() == 19 && s.Automate() == 0, s)
	for i := range 115 {
		s.Strike(l.Now + int64(i)*350)
	}
	check(t, l.Total[Streak] == 100 && l.Combo == 100 && l.Total[Taps] == 115, s)
	s.TickLife(l.Now+41500, false)
	check(t, l.Combo == 0, s)
}
func TestUpgradeV2(t *testing.T) {
	s := mineGame(t)
	s.Mine.Train(1)
	s.Mine.Sales = 3e8
	s.Version = 2
	s.L = Life{}
	path := filepath.Join(t.TempDir(), "save.json")
	raw, _ := json.Marshal(s)
	if err := os.WriteFile(path, raw, 0600); err != nil {
		t.Fatal(err)
	}
	next, err := Load(path)
	s.Version = SaveVersion
	if err != nil || next != s {
		t.Fatal("lost v2 progress", err)
	}
	backup, err := os.ReadFile(path + ".v2.bak")
	if err != nil || string(backup) != string(raw) {
		t.Fatal("backup")
	}
	s.L.Pet = 7
	if s.Save(path, day1) == nil {
		t.Fatal("accepted invalid pet")
	}
	s.L.Pet = 0
	s.L.Buildings[0] = 4
	if s.Save(path, day1) == nil {
		t.Fatal("accepted invalid property level")
	}
}

// Exercise the expansion alongside the original journey. The exact time
// varies with crits and mineral prices, so only assert progression and saves.
func TestExpansionRoute(t *testing.T) {
	s := New()
	now := day1
	s.Resume(now)
	l := &s.L
	l.CheckIn()
	l.Craft(2)
	l.Incubate(0)
	l.Auto = 3
	l.AutoSell = 1
	for step := 0; !s.Done() && step < 4000; step++ {
		now += 500
		s.TickLife(now, false)
		s.Advance(500)
		s.Strike(now)
		for i := range Items {
			s.Resolve(i, true)
		}
		l.Hatch()
		s.BuyClick()
		if s.Work < At(100) {
			for s.Buy(s.Tool > s.Helpers) {
			}
		} else {
			s.Automate()
		}
		if s.CanBoost() {
			s.Boost()
		}
		if l.Buildings[0] == 0 && s.Cash() > 2e5 {
			s.Invest(0)
		}
	}
	if !s.Done() || !s.GoHome() || !s.Depart() {
		t.Fatal("could not finish the errand")
	}
	t.Logf("first chapter %.1fm", float64(now-day1)/60000)
	for range len(Sites) {
		start := now
		for !s.Mine.CanTravel() && now-start < 24*3600000 {
			now += 500
			s.TickLife(now, false)
			s.Advance(500)
			s.Strike(now)
			if now%5000 != 0 {
				continue
			}
			for s.BuyClick() {
			}
			s.Automate()
			for j := range 9 {
				for s.Mine.Train(j) {
				}
			}
			for j := range 9 {
				if s.Local(Estate[j].Price) < s.Cash()*.02 {
					s.Invest(j)
				}
				s.Evolve(j)
			}
			if l.House < 9 && s.Local(Houses[l.House+1].Price) < s.Cash()*.05 {
				s.Move()
			}
			if l.Pets[0] < 11 {
				l.Feed(0)
			}
			if s.BossOpen(s.Mine.Region) {
				s.StartBoss(s.Mine.Region)
			}
		}
		t.Logf("%s %.1fm", s.Mine.Site().Name, float64(now-start)/60000)
		check(t, s.Travel(), s)
	}
	for s.Move() {
	}
	check(t, l.House == 9 && s.Clicker == 9 && s.Mine.Region == 12, s)
	t.Logf("combined %.2fh", float64(now-day1)/3600000)
}
