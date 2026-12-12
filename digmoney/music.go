package main

import (
	"encoding/binary"
	"math"
	"sync/atomic"

	"github.com/hajimehoshi/ebiten/v2/audio"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

// A score has 16 bars. Each note is a scale degree, and dots are rests.
// The second eight bars answer the opening phrase with a different bass
// pattern, a higher counter-melody, and a quieter final cadence.
type score struct {
	title      string
	bpm, tonic int
	minor      bool
	roots      string
	tune       [8]string
}

var scores = []score{
	{"숟가락 행진곡", 112, 60, false, "1451642514536245", [8]string{
		"3.565.32", "1.3.6.5.", "2.345.27", "8...5.32",
		"6.813.56", "4.68..65", "2.4.6.42", "5..67.5.",
	}},
	{"막차의 자장가", 86, 57, true, "1645715116474251", [8]string{
		"5..3.215", "3..1.36.", "4..6.543", "2...5.7.",
		"7.2.4.32", "5.765...", "2.4.53.2", "1...3...",
	}},
	{"빨간 지열 펌프", 122, 55, true, "1416752114167451", [8]string{
		"1.135.32", "4.6.454.", "1.3.5.8.", "6..353..",
		"72.47.42", "5.2.5..3", "246.4.2.", "1.5.3.1.",
	}},
	{"대파와 은하수", 96, 62, false, "4162531541625371", [8]string{
		"6..8.53.", "5..3.21.", "3.6.8..6", "4...6.42",
		"7..5.3.2", "5.32.75.", "8..5.6.8", "5...2...",
	}},
}

func theme(s *game.State) int {
	if s.Mine.Active {
		return [...]int{2, 2, 3, 0, 3, 1, 3, 1, 0, 2, 3, 1}[s.Mine.Region%12]
	}
	return [...]int{0, 0, 1, 2, 3}[s.Zone()]
}
func (s score) note(degree int) float64 {
	scale := [...]int{0, 2, 4, 5, 7, 9, 11}
	if s.minor {
		scale = [...]int{0, 2, 3, 5, 7, 8, 10}
	}
	midi := s.tonic + 12*((degree-1)/7) + scale[(degree-1)%7]
	return 440 * math.Exp2(float64(midi-69)/12)
}

type soundtrack struct {
	next          atomic.Int32
	current, step int
	noise         uint32
	tail          [hz * 2][2]float32
	block         [hz * 2]byte
	ready         []byte
}

func (m *soundtrack) playNote(freq, dur, volume, pan float64, voice int) {
	n := int(hz * dur)
	delta := 2 * math.Pi * freq / hz
	for j := range n {
		t := float64(j) / float64(n)
		phase := delta * float64(j)
		env := math.Min(1, float64(j)/320) * (1 - t) * (1 - t)
		a := math.Sin(phase)
		switch voice {
		case 0: // Soft mallet and short, bright overtone
			a += .28*math.Sin(2.003*phase)*(1-t) + .12*math.Sin(3*phase)
		case 1: // Warm triangle bass
			a -= .11 * math.Sin(phase*3)
		case 2: // Plucked arpeggio
			a += .4*math.Sin(phase*3) + .15*math.Sin(phase*5)
		case 3: // Breath behind the melody
			a = math.Sin(phase) + .6*math.Sin(phase*1.005)
			env *= math.Min(t*6, 1)
		case 4:
			a = math.Sin(phase * (1.7 - .65*t))
		case 5:
			m.noise = m.noise*1664525 + 1013904223
			a = float64(m.noise)/2147483648 - 1
		}
		v := volume * a * env
		m.tail[j][0] += float32(v * (1 - pan))
		m.tail[j][1] += float32(v * (1 + pan))
	}
}
func (m *soundtrack) render() {
	if i := int(m.next.Load()); i != m.current {
		m.current = i
		m.step = 0
	}
	s := scores[m.current]
	n := hz * 30 / s.bpm
	d := float64(n) / hz
	bar, beat := m.step/8, m.step%8
	root := int(s.roots[bar] - '0')
	lead := s.tune[bar%8][beat]
	if lead != '.' {
		pitch := s.note(int(lead - '0'))
		if bar >= 8 && beat == 0 {
			pitch = s.note(root + 7)
		}
		m.playNote(pitch, 2.15*d, .083, -.06, 0)
		m.playNote(pitch*2, 1.1*d, .011, .26, 3)
	}
	if beat == 0 || beat == 4 {
		bass := s.note(root) * .25
		if beat == 4 && bar%2 == 1 {
			bass = s.note(root+4) * .25
		}
		m.playNote(bass, 3.9*d, .10, 0, 1)
		m.playNote(53, .14, .063, 0, 4)
	}
	if beat == 0 {
		for i := range 3 {
			m.playNote(s.note(root+2*i)/2, 5*d, .027, float64(i-1)*.3, 3)
		}
	}
	if beat%2 == 1 || bar >= 8 && beat == 6 {
		arpeggio := []int{0, 0, 2, 2, 4, 4, 7, 2}[beat]
		m.playNote(s.note(root+arpeggio)/2, 1.8*d, .043, .24, 2)
		m.playNote(0, .045, .011, -.3, 5)
	}
	if (beat == 2 || beat == 6) && s.bpm >= 110 {
		m.playNote(0, .09, .032, .05, 5)
	}
	m.ready = m.block[:n*4]
	for j := 0; j < n; j++ {
		for ch := range 2 {
			value := min(float32(.98), max(float32(-.98), m.tail[j][ch]))
			binary.LittleEndian.PutUint16(m.ready[j*4+ch*2:], uint16(int16(value*32767)))
		}
	}
	copy(m.tail[:], m.tail[n:])
	clear(m.tail[len(m.tail)-n:])
	m.step = (m.step + 1) % 128
}
func (m *soundtrack) Read(b []byte) (int, error) {
	n := 0
	for n < len(b) {
		if len(m.ready) == 0 {
			m.render()
		}
		k := copy(b[n:], m.ready)
		n += k
		m.ready = m.ready[k:]
	}
	return n, nil
}

type musicPlayer struct {
	stream soundtrack
	player *audio.Player
	active bool
}

func music(ctx *audio.Context) *musicPlayer {
	m := &musicPlayer{}
	player, err := ctx.NewPlayer(&m.stream)
	if err != nil {
		return nil
	}
	m.player = player
	return m
}
func (m *musicPlayer) sync(s *game.State, focus bool) {
	if m == nil {
		return
	}
	m.stream.next.Store(int32(theme(s)))
	play := focus && !s.MusicOff
	if play == m.active {
		return
	}
	if play {
		m.player.Play()
	} else {
		m.player.Pause()
	}
	m.active = play
}
