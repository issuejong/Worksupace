package art

import (
	"math"
	"math/rand/v2"
)

func rng(seed uint64) *rand.Rand { return rand.New(rand.NewPCG(23, seed)) }
func (p Canvas) cloud(x, y int) {
	for _, s := range [][3]int{{0, 0, 11}, {13, -5, 16}, {28, 1, 12}, {40, 5, 8}} {
		p.Oval(x+s[0], y+s[1], s[2]+2, s[2], 0xd0f4f9)
		p.Oval(x+s[0], y+s[1]-3, s[2], s[2]-2, 0xffffeb)
	}
	p.Box(x-20, y+6, 78, 6, 3, 0xe7fcff)
	p.Rect(x+65, y+9, 8, 2, 0xfffdea)
}
func (p Canvas) bush(x, y, r int, colors [4]int, seed *rand.Rand) {
	for i := range 3 {
		p.Oval(x-i, y-i*r/5, r-i, r*2/3, colors[i])
		for range 12 {
			dx := seed.IntN(r*2) - r
			dy := int(math.Sqrt(float64(r*r-dx*dx)) * .6)
			p.Oval(x+dx, y-dy-i*r/6, 2+r/5, 2+r/5, colors[i])
		}
	}
	for range r {
		xx, yy := x+seed.IntN(r*2)-r, y-seed.IntN(r)-r/8
		p.Rect(xx, yy, 4, 2, colors[1+seed.IntN(3)])
	}
}
func (p Canvas) house(x, y int) {
	// Plaster, shuttered windows, brick chimney and tiled eaves.
	p.Rect(x+69, y-34, 14, 27, 0x8c4b45)
	p.Rect(x+71, y-31, 9, 23, 0xdb7354)
	p.Rect(x+66, y-36, 20, 6, 0x884044)
	p.Rect(x+68, y-35, 16, 2, 0xf59b66)
	p.Rect(x, y+12, 93, 57, 0x924e44)
	p.Rect(x+3, y+13, 87, 55, 0xffd595)
	for i := range 2 {
		a := x + 10 + i*52
		p.Rect(a-3, y+28, 26, 25, 0xb25b38)
		p.Rect(a, y+29, 20, 21, 0xfff6c7)
		p.Rect(a+2, y+31, 16, 16, 0x4385ae)
		p.Rect(a+2, y+38, 16, 9, 0x89d4da)
		p.Rect(a+9, y+31, 2, 16, Cream)
		p.Rect(a+2, y+38, 16, 2, Cream)
		p.Rect(a-4, y+50, 28, 3, 0x934131)
	}
	p.Rect(x+35, y+35, 20, 33, 0xae5934)
	p.Rect(x+38, y+37, 14, 30, 0xe98c41)
	p.Rect(x+48, y+51, 2, 3, Gold)
	for i := range 8 {
		w := i * 5
		p.Rect(x+10-w/2, y-19+i*5, 73+w, 6, 0x7e3640)
		p.Rect(x+12-w/2, y-18+i*5, 69+w, 4, 0xd84f38)
		for j := 0; j < 66+w; j += 9 {
			p.Rect(x+13-w/2+j, y-18+i*5, 6, 2, 0xff8852)
		}
	}
	p.Rect(x-9, y+20, 111, 4, 0x743941)
	p.Box(x+34, y-9, 25, 23, 5, 0x983b37)
	p.Box(x+36, y-7, 21, 20, 4, Paper)
	p.Oval(x+46, y+3, 6, 6, 0x844849)
	p.Oval(x+46, y+3, 4, 4, 0x5890ac)
	p.Rect(x+46, y-1, 1, 9, Paper)
	p.Rect(x+42, y+3, 9, 1, Paper)
}
func (p Canvas) yard(t int) {
	r := rng(1)
	for i, c := range []int{0x5ec4f2, 0x6dcff6, 0x7ad9fa, 0x8edffa, 0xa0e7fa, 0xb2edfb, 0xbff1f8, 0xd9f9f1} {
		p.Rect(0, i*20, Field, 20, c)
	}
	for _, a := range [][2]int{{8, 80}, {141, 46}, {271, 75}, {359, 45}} {
		p.cloud((a[0]+t/9+70)%470-70, a[1])
	}
	for i := range 2 {
		for x := 0; x < Field; x += 3 {
			h := int(15*math.Cos(float64(x+i*63)/29) + 7*math.Sin(float64(x)/12))
			p.Rect(x, 113+i*20+h, 3, 74, []int{0x6cc6bf, 0x53b7a6}[i])
		}
	}
	distant := [4]int{0x328883, 0x47a579, 0x79c568, 0xb3dc66}
	close := [4]int{0x1f584a, 0x308249, 0x63ae37, 0xb8df46}
	for x := -5; x < Field; x += 21 {
		p.bush(x, 164, 19+r.IntN(14), distant, r)
	}
	p.house(30, 112)
	for _, x := range []int{-8, 333, 378} {
		p.Line(x-9, 175, x, 77, 25, 0x6b3736)
		p.Line(x-13, 175, x-5, 87, 14, 0xa45a37)
		p.Line(x-6, 145, x-32, 118, 10, 0x6b3736)
		p.Line(x-10, 145, x-32, 118, 5, 0xba6c36)
		for i := range 3 {
			p.bush(x-25+i*22, 117-(i%2)*26, 32, close, r)
		}
	}
	for i := range 2 {
		p.Rect(0, 163+i*12, Field, 7, 0xad703e)
		p.Rect(0, 163+i*12, Field, 4, 0xffdd99)
	}
	for x := -5; x < Field; x += 16 {
		p.Box(x, 153, 12, 35, 4, 0x98593a)
		p.Box(x+1, 154, 10, 31, 4, 0xf6c17a)
		p.Box(x+1, 154, 7, 27, 3, 0xffe7a9)
		p.Rect(x+4, 164, 2, 2, 0x965339)
		p.Rect(x+4, 176, 2, 2, 0x965339)
	}
	for _, x := range []int{0, 28, 110, 255, 282, 323, 359, 382} {
		p.bush(x, 185, 16+r.IntN(10), close, r)
	}
	p.Rect(0, 185, Field, 42, 0x78bd36)
	p.Rect(0, 191, Field, 31, 0xb2d749)
	for range 180 {
		x, y := r.IntN(Field), 186+r.IntN(37)
		p.Rect(x, y, 2+r.IntN(10), 2, []int{0xd8e957, 0x9bcc47, 0x8bbe34}[r.IntN(3)])
	}
	for _, x := range []int{5, 13, 26, 42, 52, 106, 117, 134, 247, 262, 289, 348, 362, 371} {
		y := 189 + r.IntN(32)
		p.Line(x, y, x+2, y-9, 2, 0x39943e)
		p.Rect(x-3, y-4, 4, 2, 0x449234)
		c := []int{Cream, 0xff886e, 0xfffad9, Gold}[r.IntN(4)]
		p.Rect(x-2, y-10, 7, 3, c)
		p.Rect(x, y-12, 3, 7, c)
		p.Rect(x, y-10, 3, 3, 0xf59c22)
	}
	// A tipped pot and a stray sprout.
	p.Oval(74, 211, 19, 3, 0x6e9b32)
	p.Box(62, 196, 21, 14, 3, 0x873f30)
	p.Box(64, 198, 18, 10, 2, 0xe06c36)
	p.Box(76, 193, 8, 20, 2, 0x944533)
	p.Rect(77, 195, 5, 14, 0xff9953)
	p.Oval(87, 209, 10, 3, Brown)
	p.Line(90, 210, 94, 197, 2, 0x216a4d)
	p.Oval(98, 197, 5, 3, 0x42853d)
	p.Oval(90, 198, 4, 3, 0x67ad28)
	for j := range 7 {
		x := (t/3+j*67)%400 - 10
		y := (t/5+37*j)%140 + 56
		p.Line(x, y, x+4, y-2, 2, 0x86be31)
		p.Rect(x+2, y-2, 3, 1, 0xd8f557)
	}
}

var rock = [5][5]int{
	{0x6b3835, 0x915036, 0xca733e, 0xfaa354, 0x46293a},
	{0x5c2e44, 0x8d4046, 0xbd6347, 0xfb9f66, 0x391d3b},
	{0x383656, 0x545470, 0x888298, 0xcba37f, 0x25263e},
	{0x67415b, 0x9a5061, 0xce7d71, 0xffbd86, 0x442f4f},
	{0x30294f, 0x58417c, 0x8065b4, 0xc3a1eb, 0x211b40},
}

func (p Canvas) underground(zone, t int, depth float64) {
	r := rng(42)
	c := rock[zone]
	p.Rect(0, 0, Field, 226, c[4])
	for y := 0; y < 10; y++ {
		for x := -1; x < 14; x++ {
			p.Box(x*30+y%2*15, y*28-int(depth*6)%28, 29, 27, 4, c[0])
			p.Rect(x*30+y%2*15+4, y*28-int(depth*6)%28+2, 17, 2, c[1])
		}
	}
	switch zone {
	case 1:
		p.Frame(68, 73, 238, 131, 0x53a69b, 0x88d5b0, 0x275466)
		for x := 76; x < 300; x += 34 {
			p.Rect(x, 117, 28, 77, 0x304665)
			for i := range 4 {
				for j := range 3 {
					p.Rect(x+3+j*8, 119+i*18, 6, 12, []int{0xf27d49, Gold, 0x79cce8}[r.IntN(3)])
				}
			}
		}
		for i := range 15 {
			col := Cream
			if i%2 == 0 {
				col = 0xe95143
			}
			p.Box(59+i*17, 92, 17, 24, 3, col)
		}
		p.Frame(110, 65, 154, 34, 0x297575, 0x4fafa3, 0x20404d)
		p.Center(187, 77, Cream, Bold, "행 운 문 방 구")
		p.Box(33, 126, 43, 77, 7, Ink)
		p.Box(35, 128, 39, 72, 6, 0xd75235)
		p.Box(38, 132, 33, 35, 5, 0x80e4eb)
		for i := range 13 {
			p.Oval(42+i%4*8, 160-i/4*6, 4, 4, []int{Gold, 0xe95544, 0x4cbf87, 0x4788dd}[r.IntN(4)])
		}
		p.Oval(54, 178, 8, 8, Cream)
		p.Rect(49, 176, 11, 4, Ink)
		p.Rect(43, 190, 23, 6, Ink)
	case 2:
		p.Rect(0, 94, Field, 94, 0x141932)
		for i := range 18 {
			p.Rect(i*23, 183, 13, 6, Ink)
		}
		p.Rect(0, 181, Field, 2, 0xf6c97d)
		x := Field - t%960
		for j := range 5 {
			a := x + j*108
			p.Box(a, 119, 106, 60, 9, 0x99b0c8)
			p.Rect(a, 160, 106, 8, 0x3671a0)
			for i := range 4 {
				p.Box(a+8+i*24, 127, 18, 25, 3, Ink)
				p.Rect(a+10+i*24, 129, 14, 20, 0xffd788)
			}
		}
		for _, x := range []int{51, 291} {
			p.Rect(x, 38, 23, 162, Ink)
			p.Rect(x+3, 38, 16, 162, c[2])
			p.Rect(x+3, 131, 16, 17, 0xf4bc38)
		}
		p.Frame(106, 68, 161, 30, 0x274064, 0x486788, 0x182436)
		p.Center(187, 78, Gold, Bold, "막차   23:59    연착")
	case 3:
		p.Rect(0, 119, Field, 83, 0x4eaaa7)
		p.Rect(0, 133, Field, 56, 0x68d8c0)
		for range 64 {
			p.Rect((r.IntN(Field)+t/7)%Field, 134+r.IntN(55), 8+r.IntN(18), 2, 0xacefc3)
		}
		p.Friend(68, 145, 6, 4, t)
		p.Oval(65, 178, 55, 6, 0x9cecd3)
		for i := range 13 {
			p.Oval(12+i*30, 191, 19, 10, c[0])
			p.Oval(12+i*30, 188, 15, 7, c[2])
		}
		for i := range 15 {
			p.Oval(r.IntN(Field), 175-(i*29+t/3)%105, 4, 5, 0xffe6c9)
		}
		p.Panel(208, 73, 119, 32)
		p.Center(267, 82, Brown, Bold, "공룡탕   영업 중")
	case 4:
		p.Rect(0, 0, Field, 196, 0x2f2861)
		for range 70 {
			p.Star(r.IntN(Field), r.IntN(180), 1+r.IntN(2), 0xfff3ae)
		}
		p.Oval(271, 88, 31, 31, 0xffe999)
		p.Oval(260, 78, 28, 28, 0x2f2861)
		for i := range 16 {
			h := r.IntN(60) + 23
			a := i * 25
			p.Rect(a, 190-h, 24, h, 0x584991)
			for j := range h / 12 {
				p.Rect(a+4, 194-h+12*j, 5, 6, Gold)
				p.Rect(a+15, 194-h+12*j, 5, 6, 0x9b83c2)
			}
		}
		p.house(10, 133)
		p.house(293, 133)
	}
	p.Rect(0, 201, Field, 26, c[1])
	for range 70 {
		p.Rect(r.IntN(Field), 202+r.IntN(20), r.IntN(9)+2, 2, c[2])
	}
}
func (p Canvas) soil(zone, t int, depth float64) {
	r := rng(68)
	c := rock[zone]
	p.Rect(0, 223, Field, Height-223, c[0])
	for j := -1; j < 9; j++ {
		for i := -1; i < 17; i++ {
			x := i*25 + j%2*12
			y := 235 + j*20 - int(depth*8)%20
			p.Box(x, y, 23, 18, 4, c[1])
			p.Rect(x+3, y+1, 9, 2, c[2])
			p.Rect(x+16, y+9, 3, 3, c[0])
		}
	}
	p.Rect(0, 222, Field, 15, c[2])
	for x := 0; x < Field; x += 5 {
		p.Rect(x, 231, 5, r.IntN(13)+4, c[2])
		p.Rect(x, 227, 5, r.IntN(5)+3, c[3])
		if zone == 0 {
			p.Rect(x, 222, 5, 6+r.IntN(5), 0x4f832d)
			p.Rect(x, 220, 5, 6+r.IntN(4), 0x93c642)
			p.Rect(x, 219, 5, 4, 0xc5eb48)
		}
	}
	for _, x := range []int{14, 130, 215, 310, 357} {
		a := x + r.IntN(20) - 9
		p.Line(x, 234, a, 251, 3, c[2])
		p.Line(a, 251, a-7, 260, 2, c[2])
		p.Line(a, 247, a+5, 252, 2, c[2])
	}
	for i, x := range []int{27, 59, 115, 242, 291, 334, 356} {
		y := 246 + (i*17+int(depth*12))%46
		if zone == 0 {
			p.Coin(x, y, 1)
		} else {
			gem := []int{Gold, 0x4cdcf5, 0xf59342, 0x88f4da, 0xdab5ff}[zone]
			p.Box(x-7, y-8, 15, 17, 6, Ink)
			p.Box(x-5, y-6, 11, 13, 4, gem)
			p.Rect(x-2, y-4, 3, 5, Cream)
		}
		if (t/24+i)%3 == 0 {
			p.Star(x+7, y-7, 3, 0xfff8ba)
		}
	}
}
func (p Canvas) World(zone, t int, depth float64) {
	if zone == 0 {
		p.yard(t)
	} else {
		p.underground(zone, t, depth)
	}
	p.soil(zone, t, depth)
}
