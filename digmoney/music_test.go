package main

import (
	"encoding/binary"
	"io"
	"math"
	"os"
	"testing"
)

func TestMusic(t *testing.T) {
	m := &soundtrack{}
	for i, s := range scores {
		m.next.Store(int32(i))
		var power, peak float64
		var frames int
		var sample []byte
		for bar := range 128 {
			m.render()
			if bar < 20 && os.Getenv("DIG_MUSIC") != "" {
				sample = append(sample, m.ready...)
			}
			for b := m.ready; len(b) >= 4; b = b[4:] {
				value := float64(int16(binary.LittleEndian.Uint16(b))) / 32768
				power += value * value
				peak = max(peak, math.Abs(value))
				frames++
			}
		}
		rms := math.Sqrt(power / float64(frames))
		if rms < .01 || peak >= .975 || m.step != 0 {
			t.Fatal("music level or loop", peak, rms, m.step)
		}
		t.Logf("%s %.1fs peak %.3f RMS %.3f", s.title, float64(frames)/hz, peak, rms)
		if len(sample) > 0 {
			if err := os.WriteFile(os.Getenv("DIG_MUSIC")+"/"+s.title+".pcm", sample, 0644); err != nil {
				t.Fatal(err)
			}
		}
	}
	if _, err := io.ReadFull(m, make([]byte, 40313)); err != nil {
		t.Fatal(err)
	}
}
