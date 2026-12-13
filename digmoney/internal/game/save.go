package game

import (
	"encoding/json"
	"errors"
	"fmt"
	"os"
	"path/filepath"
)

func (s State) valid() bool {
	if s.Version != SaveVersion || !s.L.Valid() || !s.chapterValid() || s.Tool < 0 || s.Tool >= len(Tools) || s.Helpers < 0 || s.Helpers >= len(Crew) || s.Rebirths < 0 ||
		s.Work < 0 || s.Work > s.Highest || s.Highest > Bottom || s.TimeMS < 0 || s.BestMS < 0 || s.Home && !s.Done() ||
		s.Returned&^s.Seen != 0 || s.Seen&^All != 0 || s.Given&^s.Returned != 0 || s.Rewarded&^s.Returned != 0 ||
		s.Pending&s.Returned != 0 || s.Sold&s.Returned&^s.Mine.Recovered != 0 || s.Pending&s.Sold != 0 || s.Given&s.Rewarded != 0 {
		return false
	}
	var cost, sales, tips, mined int64
	var found uint16
	for i, l := range Items {
		if s.Work >= At(l.Depth) {
			found |= 1 << i
		}
		if s.Sold&(1<<i) != 0 {
			sales += l.Value
		}
		if s.Rewarded&(1<<i) != 0 {
			tips += l.Value
		}
	}
	for _, l := range Layers {
		mined += max(0, min(s.Work, At(l.End))-At(l.Start)) * l.Rate
	}
	for _, c := range ToolCost[:s.Tool+1] {
		cost += c
	}
	for _, c := range HireCost[:s.Helpers+1] {
		cost += c
	}
	for _, c := range clickPrice[:s.PaidClicks] {
		cost += c
	}
	if s.Home {
		cost += Leek
	}
	return s.Money() >= 0 && s.Spent == cost && s.Mined == mined && s.Tips == tips && s.Sales == sales &&
		found == s.Pending|s.Sold|s.Given|s.Rewarded|s.Mine.Recovered && found&^s.Seen == 0
}

// Never silently replace a broken or newer-format save with an empty run.
func Load(path string) (State, error) {
	data, err := os.ReadFile(path)
	if errors.Is(err, os.ErrNotExist) {
		return New(), nil
	}
	if err != nil {
		return State{}, err
	}
	var s State
	if err = json.Unmarshal(data, &s); err != nil {
		return State{}, err
	}
	legacy := s.Version
	if legacy == 1 {
		// A v1 completion opens the new route. Keep past return/rebirth bonuses.
		s.MusicOff = s.Silent
	}
	if legacy >= 1 && legacy < SaveVersion {
		s.Version = SaveVersion
		if s.L.Boss > 0 {
			s.L.Duel = BossRound{High: 7, Changed: s.L.Deadline - BossDuration}
		}
	}
	if !s.valid() {
		return State{}, fmt.Errorf("invalid save at %s", path)
	}
	if legacy >= 1 && legacy < SaveVersion {
		// Preserve the original before this version writes its first checkpoint.
		backup := fmt.Sprintf("%s.v%d.bak", path, legacy)
		f, err := os.OpenFile(backup, os.O_CREATE|os.O_EXCL|os.O_WRONLY, 0600)
		if err == nil {
			_, writeErr := f.Write(data)
			closeErr := f.Close()
			if writeErr != nil || closeErr != nil {
				os.Remove(backup)
				return State{}, errors.Join(writeErr, closeErr)
			}
		} else if !errors.Is(err, os.ErrExist) {
			return State{}, err
		}
	}
	return s, nil
}
func (s *State) Save(path string, now int64) error {
	if !s.valid() {
		return errors.New("inconsistent save")
	}
	s.SavedAt = max(now, s.SavedAt)
	b, err := json.Marshal(s)
	if err != nil {
		return err
	}
	dir := filepath.Dir(path)
	if err = os.MkdirAll(dir, 0700); err != nil {
		return err
	}
	tmp, err := os.CreateTemp(dir, "save-*.tmp")
	if err != nil {
		return err
	}
	defer os.Remove(tmp.Name())
	_, err = tmp.Write(b)
	if err == nil {
		err = tmp.Sync()
	}
	closeErr := tmp.Close()
	if err != nil {
		return err
	}
	if closeErr != nil {
		return closeErr
	}
	return os.Rename(tmp.Name(), path)
}
