// Package art draws the game at its native pixel resolution. It doesn't need
// a window, so tests and the Windows icon generator share the same artwork.
package art

import (
	"bufio"
	"bytes"
	"compress/gzip"
	"embed"
	"image"
	"image/color"
	"image/draw"
	"math"
	"strconv"
	"strings"
	"sync"
)

const (
	Width  = 576
	Height = 360
	Field  = 374
	Ink    = 0x322339
	Cream  = 0xfff3cd
	Paper  = 0xffe4a8
	Gold   = 0xffda48
	Brown  = 0x703e32
	Teal   = 0x1b786c
)

type Canvas struct{ *image.RGBA }

func New(w, h int) Canvas   { return Canvas{image.NewRGBA(image.Rect(0, 0, w, h))} }
func rgba(c int) color.RGBA { return color.RGBA{uint8(c >> 16), uint8(c >> 8), uint8(c), 255} }
func (p Canvas) Rect(x, y, w, h, c int) {
	b := image.Rect(x, y, x+w, y+h).Intersect(p.Bounds())
	if w <= 0 || h <= 0 || b.Empty() {
		return
	}
	i := p.PixOffset(b.Min.X, b.Min.Y)
	row := p.Pix[i : i+b.Dx()*4]
	for j := 0; j < len(row); j += 4 {
		row[j] = byte(c >> 16)
		row[j+1] = byte(c >> 8)
		row[j+2] = byte(c)
		row[j+3] = 255
	}
	for k := 1; k < b.Dy(); k++ {
		copy(p.Pix[i+k*p.Stride:], row)
	}
}
func (p Canvas) Shade() {
	draw.Draw(p, p.Bounds(), image.NewUniform(color.RGBA{18, 13, 30, 160}), image.Point{}, draw.Over)
}
func (p Canvas) Box(x, y, w, h, r, c int) {
	p.Rect(x, y+r, w, h-2*r, c)
	for i := range r {
		p.Rect(x+r-i, y+i, w-2*(r-i), 1, c)
		p.Rect(x+r-i, y+h-1-i, w-2*(r-i), 1, c)
	}
}
func (p Canvas) Oval(x, y, rx, ry, c int) {
	for i := -ry; i <= ry; i++ {
		w := int(math.Round(float64(rx) * math.Sqrt(1-float64(i*i)/float64(ry*ry))))
		p.Rect(x-w, y+i, 2*w+1, 1, c)
	}
}
func abs(i int) int {
	if i < 0 {
		return -i
	}
	return i
}
func (p Canvas) Line(x, y, a, b, width, c int) {
	steps := max(abs(a-x), abs(b-y), 1)
	for i := 0; i <= steps; i++ {
		p.Rect(x+(a-x)*i/steps-width/2, y+(b-y)*i/steps-width/2, width, width, c)
	}
}
func (p Canvas) Star(x, y, r, c int) {
	p.Rect(x-r, y, 2*r+1, 1, c)
	p.Rect(x, y-r, 1, 2*r+1, c)
	if r >= 3 {
		p.Rect(x-1, y-1, 3, 3, c)
	}
}
func (p Canvas) sprite(cx, cy, k int, rows []string, colors map[byte]int) {
	for y, row := range rows {
		for x := range row {
			if c, ok := colors[row[x]]; ok {
				p.Rect(cx+(x-len(row)/2)*k, cy+(y-len(rows)/2)*k, k, k, c)
			}
		}
	}
}

//go:embed *.bdf.gz Galmuri-LICENSE.txt
var files embed.FS

type glyph struct {
	advance int
	dots    []image.Point
}
type font map[rune]glyph
type Face int

const (
	Small Face = iota
	Normal
	Bold
)

var fonts [3]font
var initFonts sync.Once

func loadFont(file string, capHeight int) font {
	data, err := files.ReadFile(file + ".bdf.gz")
	if err != nil {
		panic(err)
	}
	z, err := gzip.NewReader(bytes.NewReader(data))
	if err != nil {
		panic(err)
	}
	defer z.Close()
	s := bufio.NewScanner(z)
	result := font{}
	var code rune
	var glyphWidth, w, h, left, bottom int
	for s.Scan() {
		line := s.Text()
		switch {
		case strings.HasPrefix(line, "ENCODING "):
			v, _ := strconv.Atoi(line[9:])
			code = rune(v)
		case strings.HasPrefix(line, "DWIDTH "):
			glyphWidth, _ = strconv.Atoi(strings.Fields(line)[1])
		case strings.HasPrefix(line, "BBX "):
			a := strings.Fields(line)
			w, _ = strconv.Atoi(a[1])
			h, _ = strconv.Atoi(a[2])
			left, _ = strconv.Atoi(a[3])
			bottom, _ = strconv.Atoi(a[4])
		case line == "BITMAP":
			g := glyph{advance: glyphWidth}
			for y := 0; y < h && s.Scan(); y++ {
				if code > 0xd7a3 || code > 0x3200 && code < 0xac00 {
					continue
				}
				row, _ := strconv.ParseUint(s.Text(), 16, 64)
				for x := range w {
					if row&(1<<(len(s.Bytes())*4-1-x)) != 0 {
						g.dots = append(g.dots, image.Pt(x+left, y+capHeight-h-bottom))
					}
				}
			}
			if code <= 0xd7a3 {
				result[code] = g
			}
		}
	}
	if s.Err() != nil {
		panic(s.Err())
	}
	return result
}
func (f Face) get() font {
	initFonts.Do(func() {
		fonts[0] = loadFont("Galmuri9", 9)
		fonts[1] = loadFont("Galmuri11", 11)
		fonts[2] = loadFont("Galmuri11-Bold", 11)
	})
	return fonts[f]
}
func Measure(f Face, text string) int {
	w := 0
	glyphs := f.get()
	for _, ch := range text {
		w += glyphs[ch].advance
	}
	return w
}
func (p Canvas) Print(x, y, c int, f Face, k int, str string) {
	glyphs := f.get()
	for _, r := range str {
		g, ok := glyphs[r]
		if !ok {
			g = glyphs['?']
		}
		for _, d := range g.dots {
			if k == 1 {
				p.SetRGBA(x+d.X, y+d.Y, rgba(c))
			} else {
				p.Rect(x+d.X*k, y+d.Y*k, k, k, c)
			}
		}
		x += g.advance * k
	}
}
func (p Canvas) Center(x, y, c int, f Face, text string) {
	p.Print(x-Measure(f, text)/2, y, c, f, 1, text)
}
func (p Canvas) Right(x, y, c int, f Face, text string) {
	p.Print(x-Measure(f, text), y, c, f, 1, text)
}
func (p Canvas) Outline(x, y, c, bg int, f Face, k int, text string) {
	for dx := -1; dx <= 1; dx++ {
		for dy := -1; dy <= 1; dy++ {
			p.Print(x+dx, y+dy, bg, f, k, text)
		}
	}
	p.Print(x, y, c, f, k, text)
}
func (p Canvas) Frame(x, y, w, h, fill, light, dark int) {
	p.Box(x, y+2, w, h, 4, Ink)
	p.Box(x, y, w, h, 4, Ink)
	p.Box(x+2, y+2, w-4, h-4, 3, dark)
	p.Box(x+2, y+2, w-4, h-7, 3, light)
	p.Box(x+4, y+4, w-8, h-10, 2, fill)
}
func (p Canvas) Panel(x, y, w, h int) { p.Frame(x, y, w, h, Cream, 0xfffcdf, 0xe69a58) }
func (p Canvas) Coin(x, y, k int) {
	p.sprite(x, y, k, []string{
		"....#######....", "..##yyyyyyy##..", ".#ywwwwwwwyyo#.", ".#ywoooyyyoyo#.",
		"#ywooyyyyyyoob#", "#ywooyyoyyyoob#", "#ywooyboyyyoob#", "#yyooyboyyyoob#",
		"#yyooyboyyyoob#", "#yyoyyboyyoyob#", "#oyoyyyyyyoyob#", ".#oyooooooyob#.",
		".#ooyyyyyyobb#.", "..##ooooobb##..", "....#######....",
	}, map[byte]int{'#': 0x743829, 'w': 0xffffcf, 'o': 0xf59a21, 'y': Gold, 'b': 0xb85020})
}
func (p Canvas) Leek(x, y, k int) {
	for i := -1; i <= 1; i++ {
		p.Line(x-k*3, y+9*k, x+i*4*k, y-4*k, k*5, Ink)
		p.Line(x+i*4*k, y-4*k, x+(i*5+3)*k, y-(10+i)*k, k*5, Ink)
	}
	for i := -1; i <= 1; i++ {
		p.Line(x-k*3, y+9*k, x+i*4*k, y-4*k, k*3, 0xfaf6bd)
		p.Line(x+i*4*k, y-4*k, x+(i*5+3)*k, y-(10+i)*k, k*3, 0x359849+i*0x132100)
	}
	p.Line(x-6*k, y+2*k, x+2*k, y+4*k, k*3, 0xd64b36)
}
func Icon() image.Image {
	p := New(64, 64)
	p.Box(1, 1, 62, 62, 12, Ink)
	p.Box(4, 4, 56, 56, 10, 0x29958a)
	p.Box(6, 6, 52, 50, 9, 0x52c5ab)
	p.Line(10, 52, 33, 34, 10, Ink)
	p.Line(10, 52, 33, 34, 5, 0xcde0e7)
	p.Oval(38, 33, 18, 12, Ink)
	p.Oval(38, 33, 15, 10, 0xfffdec)
	p.Coin(37, 24, 2)
	p.Star(14, 17, 5, 0xffffdf)
	p.Star(49, 46, 3, Gold)
	return p.RGBA
}
