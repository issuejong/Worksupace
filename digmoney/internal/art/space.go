package art

import "math"

type terrain struct{ sky, haze, rim, ground, light, crystal int }

var terrains = []terrain{
	{0x481937, 0xcf4430, 0xffaa35, 0x56263a, 0x9c4741, 0xffbc31},
	{0x251e40, 0x803544, 0xf27730, 0x33283c, 0x62505d, 0xff6633},
	{0x171c4e, 0x474a96, 0x91b0fd, 0x57527c, 0xa7b0d5, 0xffe290},
	{0x7e4058, 0xdf7160, 0xffbf77, 0x783843, 0xc26445, 0x9ef160},
	{0x151533, 0x433579, 0xe970ba, 0x422949, 0xa3567b, 0x4bfadd},
	{0x493469, 0x8a5884, 0xffce88, 0x442945, 0x875c72, 0xffe946},
	{0x193259, 0x5375a1, 0xffcca2, 0x59496b, 0xa38b9b, 0xf7b651},
	{0x142f54, 0x277495, 0x69ebde, 0x173c6a, 0x439dc2, 0x8affff},
	{0x292052, 0x5563a3, 0xffa2ca, 0x44375c, 0x8778b5, 0xf59cca},
	{0x932d3b, 0xe2662d, 0xffe99c, 0x561d2f, 0xbe4734, 0xffe65a},
	{0x422054, 0xa55694, 0xffcddb, 0x493370, 0xbc8fb7, 0xacffdb},
	{0x0c112c, 0x332263, 0xa355ee, 0x241d45, 0x594285, 0xff924b},
}

func groundType(i int) int {
	if i >= 12 {
		return (i*7 + 3) % 12
	}
	return i
}
func Jewel(i int) int { return terrains[groundType(i)].crystal }
func mix(a, b, n, d int) int {
	c := 0
	for _, s := range []uint{0, 8, 16} {
		c |= (((a>>s&255)*(d-n) + (b>>s&255)*n) / d) << s
	}
	return c
}
func (p Canvas) Crystal(x, y, i, k int) {
	c := Jewel(i)
	for j := -7; j <= 7; j++ {
		w := min(5, 7-abs(j))
		p.Rect(x-(w+1)*k, y+j*k, (2*w+3)*k, k, Ink)
		p.Rect(x-w*k, y+j*k, (2*w+1)*k, k, mix(c, Ink, 1, 3))
		p.Rect(x-w*k, y+j*k, (w+1)*k, k, c)
		if j < 0 {
			p.Rect(x-w*k, y+j*k, k, k, Cream)
		}
	}
	p.Star(x+2*k, y-2*k, k+1, 0xfff9eb)
}
func (p Canvas) Orb(x, y, i, r int) {
	a := terrains[groundType(i)]
	p.Oval(x, y, r+1, r+1, Ink)
	p.Oval(x, y, r, r, a.haze)
	for j := -r + 1; j <= r-1; j++ {
		w := int(math.Sqrt(float64(r*r - j*j)))
		col := mix(a.rim, a.light, abs(j+r/4), 2*r)
		if (j+r)*9/r%4 == 1 {
			col = mix(col, a.sky, 1, 4)
		}
		p.Rect(x-w, y+j, max(1, 2*w-(j+r)/4), 1, col)
	}
	if groundType(i) == 6 || groundType(i) == 4 {
		p.Line(x-r-r/2, y+r/2, x+r+r/2, y-r/2, 3, Gold)
	}
}
func (p Canvas) Site(i, t, level int, hot bool) {
	i = groundType(i)
	a := terrains[i]
	r := rng(uint64(i + 18))
	for j := range 19 {
		p.Rect(0, 10*j, Field, 10, mix(a.sky, a.haze, j, 19))
	}
	if i >= 2 {
		for n := range 73 {
			x, y := r.IntN(Field), r.IntN(176)
			p.Star(x, y, 1, 0xfff5bd)
			if (t/19+n)%13 == 0 {
				p.Star(x, y, 3, Cream)
			}
		}
	}
	switch i {
	case 0, 1:
		for j := range 14 {
			x := j * 29
			h := 90 + r.IntN(43)
			p.Box(x-5, -13, 37, h, 13, Ink)
			p.Box(x+2, -8, 20, h, 6, a.ground)
			if j%3 == 0 {
				p.Rect(x+9, h-17, 4, 114, a.rim)
				p.Rect(x+10, h-18, 2, 116, Gold)
			}
		}
		for j := range 24 {
			x := r.IntN(Field)
			y := 178 - (t/3+19*j)%72
			p.Rect(x, y, 2, 4, Gold)
		}
		if i == 0 {
			p.Oval(80, 164, 47, 14, Ink)
			p.Oval(80, 160, 44, 12, a.rim)
			p.Oval(80, 159, 35, 8, 0xe95224)
			for j := range 3 {
				x := 60 + 19*j
				y := 156 - (t/20+j)%3
				p.Oval(x, y, 7, 9, Ink)
				p.Oval(x, y, 6, 8, Cream)
				p.Oval(x, y, 3, 4, Gold)
				p.Oval(x, 142-(j*6+t/5)%30, 3, 6, 0xffc596)
			}
		} else {
			for n := range 4 {
				p.Oval(74, 132, 51-n*7, 51-n*7, []int{Ink, 0x924331, 0xff7625, 0xffc541}[n])
			}
			for j := range 8 {
				a := float64(t)/46 + float64(j)*math.Pi/4
				p.Line(74, 132, 74+int(46*math.Cos(a)), 132+int(46*math.Sin(a)), 4, Ink)
			}
			p.Oval(74, 132, 22, 22, 0xfff0a3)
		}
	case 2:
		p.Orb(89, 119, 7, 36)
		for j := range 4 {
			p.Oval(74+j*7, 105+j*5, 9, 6, 0x79c84e)
		}
		for j := range 2 {
			x := 286 + j*27
			y := 162 + j*5 - t/25%2
			for _, k := range []int{-6, 5} {
				p.Box(x+k-3, y-24, 7, 19, 3, Cream)
				p.Rect(x+k-1, y-21, 2, 11, 0xffa49e)
			}
			p.Oval(x, y, 14, 13, Ink)
			p.Oval(x, y, 12, 11, Cream)
			for _, k := range []int{-6, 4} {
				p.Rect(x+k, y-2, 3, 4, Ink)
			}
			p.Rect(x-2, y+3, 4, 2, 0xee7988)
		}
	case 3:
		p.Orb(272, 100, 3, 20)
		p.Oval(74, 171, 53, 53, Ink)
		p.Oval(74, 171, 50, 50, 0x57999d)
		for j := range 7 {
			p.Rect(45+j*9, 133, 2, 42, 0xa6e8bf)
		}
		for j := range 3 {
			p.Leek(51+j*22, 155, 2)
		}
	case 4, 8:
		for j := range 8 {
			x := (j*93+t/3)%436 - 32
			y := r.IntN(80) + 84
			if i == 8 {
				p.Line(x, y, x-38, y-20, 4, a.rim)
				p.Star(x, y, 6, Cream)
			} else {
				p.Orb(x, y, j, 7+r.IntN(10))
			}
		}
		p.Frame(255, 110, 96, 38, a.ground, a.rim, Ink)
		text := "별시장"
		if i == 8 {
			text = "우체국"
		}
		p.Center(303, 122, Cream, Bold, text)
	case 5, 6:
		p.Orb(87, 123, i, 48)
		if i == 5 {
			for n := range 4 {
				p.Oval(100, 131, 19-n*4, 8-n*2, []int{Brown, a.rim, 0xd94931, Ink}[n])
			}
			if t%117 < 16 {
				p.Line(271, 86, 245, 129, 4, Gold)
				p.Line(245, 129, 265, 126, 4, Cream)
				p.Line(265, 126, 250, 178, 3, Gold)
			}
		} else {
			p.Line(0, 161, Field, 125, 6, Ink)
			p.Line(0, 160, Field, 124, 2, Cream)
			for n := range 3 {
				x := 420 - (t+n*34)%495
				y := 150 - x/10
				p.Box(x, y, 33, 16, 4, Ink)
				p.Box(x+1, y+1, 31, 12, 3, Gold)
				p.Rect(x+6, y+3, 21, 6, Teal)
			}
		}
	case 7:
		for n := range 4 {
			for j := 0; j < Field; j += 4 {
				h := int(10*math.Sin(float64(j+t/3)/23)) + n*5
				p.Rect(j, 92+h, 4, 27, mix(a.haze, a.rim, n+1, 4))
			}
		}
		for n := range 7 {
			p.Crystal(n*59, 164+r.IntN(19), i, 4)
		}
	case 9, 11:
		x := 86
		if i == 11 {
			x = 176
		}
		for j := range 9 {
			p.Oval(x, 125, 57-j*3, 57-j*3, mix(a.haze, a.crystal, j, 8))
		}
		if i == 11 {
			p.Oval(x, 125, 34, 34, 0x100d22)
			p.Line(x-81, 141, x+81, 109, 7, a.crystal)
			p.Line(x-80, 141, x+80, 109, 2, Cream)
			p.Frame(264, 117, 86, 43, 0x70407f, 0xd87198, Ink)
			p.Center(307, 131, Cream, Bold, "대파 국밥")
		}
	case 10:
		for n := range 125 {
			x := r.IntN(Field)
			y := 185 - x/4 + r.IntN(27) - 13
			p.Star(x, y, 1+r.IntN(2), []int{Cream, a.rim, Gold}[n%3])
		}
		for n := range 3 {
			x := 46 + 32*n
			p.Oval(x, 161, 15, 10, Cream)
			p.Oval(x+8, 159, 6, 7, Ink)
			p.Oval(x-4, 160, 5, 6, Brown)
		}
	}
	for j := range 36 {
		x, y := j*12, 175+r.IntN(22)
		p.Box(x-16, y, 38, 45, 10, mix(a.haze, a.ground, 1, 2))
	}
	p.Rect(0, 197, Field, 30, a.light)
	p.Rect(0, 222, Field, 138, a.ground)
	for range 90 {
		p.Rect(r.IntN(Field), 198+r.IntN(23), r.IntN(10)+2, 2, a.rim)
	}
	for j := range 28 {
		x := j * 14
		p.Box(x-2, 218, 17, 12+r.IntN(14), 3, a.light)
		p.Rect(x, 222, 14, 3, a.rim)
		if hot {
			p.Rect(x, 220, 14, 4, Gold)
		}
	}
	for n := range 9 {
		p.Crystal(13+n*43, 238+r.IntN(13), i, 1)
	}
	// Ore conveyor and the local drill grow with the plant.
	p.Line(54, 216, 54, 180-level*2, 9, Ink)
	p.Line(54, 216, 54, 180-level*2, 5, a.rim)
	p.Box(29, 194, 59, 23, 4, Ink)
	p.Box(32, 197, 53, 17, 3, a.haze)
	for n := range 4 {
		p.Rect(37+n*12, 199, 7, 10, []int{Gold, a.crystal}[(n+t/9)%2])
	}
	p.Crystal(54, 174-level*2+t/12%3, i, 2)
	if level >= 4 {
		p.Line(22, 193, 22, 157, 5, Ink)
		p.Line(22, 157, 54, 148, 4, a.rim)
	}
	if level >= 8 {
		p.Star(54, 134, 6, Gold)
		p.Star(41, 139, 3, Cream)
	}
}
