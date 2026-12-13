package main

import (
	"encoding/binary"
	"github.com/hajimehoshi/ebiten/v2/audio"
	"math"
)

const hz = 44100

func synth(kind int) []byte {
	duration := .25
	if kind == 7 {
		duration = .48
	}
	out := make([]byte, int(hz*duration)*4)
	for j := range len(out) / 4 {
		t := float64(j) / hz
		tone := func(freq, start, decay float64) float64 {
			d := t - start
			if d < 0 {
				return 0
			}
			return math.Sin(2*math.Pi*d*freq) * math.Exp(-d*decay) * math.Min(1, d*450)
		}
		var n float64
		switch kind {
		case 8: // Correct answer
			n = .7*tone(784, 0, 27) + tone(1175, .04, 22)
		case 9: // Miss
			n = .6*tone(245, 0, 17) + .5*tone(165, .06, 24)
		case 10: // Selection
			n = .5 * tone(880, 0, 35)
		case 7:
			n = tone(659, 0, 14) + tone(830, .075, 14) + tone(988, .15, 12) + tone(1318, .23, 15)
		case 6:
			n = tone(550, 0, 49)
		default:
			n = tone(1568, .04, 26)*.55 + tone(2093, .092, 25)*.39
			if kind < 4 {
				n += tone(730-float64(kind)*132, 0, 40) + tone(158, 0, 42)*.6
			} else {
				for k := range 5 {
					n += tone(81, .03*float64(k), 31) + tone(155, .03*float64(k), 39)*.44
				}
			}
		}
		value := uint16(int16(n * 3900))
		binary.LittleEndian.PutUint16(out[j*4:], value)
		binary.LittleEndian.PutUint16(out[j*4+2:], value)
	}
	return out
}
func effects(ctx *audio.Context) func(int) {
	var sounds [11][]byte
	for i := range sounds {
		sounds[i] = synth(i)
	}
	return func(i int) { ctx.NewPlayerFromBytes(sounds[i]).Play() }
}
