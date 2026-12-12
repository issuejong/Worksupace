package art

// The same pet appears in the nursery, mine and mini window.
func (p Canvas) Pet(x, y, i, stage, t int) {
	k := stage + 1
	y -= t / 21 % 2 * 2
	c := [6]int{0x965639, 0xffd196, 0xf59349, 0x82d957, 0xdb564f, 0x68dcd4}[i]
	if i == 4 {
		for _, a := range []int{-1, 1} {
			p.Line(x, y, x+a*10*k, y-k*6, 3*k, Ink)
			p.Line(x, y, x+a*10*k, y-k*6, 2*k, 0xb03567)
		}
	}
	if i == 5 {
		p.Line(x, y-5*k, x+4*k, y-10*k, k, Ink)
		p.Oval(x+4*k, y-10*k, k, k, Gold)
	}
	if i > 0 && i < 5 {
		for _, d := range []int{-1, 1} {
			p.Box(x+d*4*k-2*k, y-8*k, 4*k, 7*k, k, Ink)
			p.Rect(x+d*4*k-k, y-7*k, 2*k, 5*k, c)
		}
	}
	p.Oval(x, y, 7*k, 6*k, Ink)
	p.Oval(x, y, 6*k, 5*k, c)
	p.Oval(x, y+2*k, 4*k, 2*k, Cream)
	for _, a := range []int{-1, 1} {
		p.Rect(x+a*3*k-k, y-k*2, 2*k, 2*k, Ink)
		p.Rect(x+a*3*k-k, y-k*2, k, k, 0xffffff)
		p.Box(x+a*3*k-k, y+5*k, 2*k, k*2, 1, Ink)
	}
	p.Rect(x-k, y+k, 2*k, k, 0xef655a)
	if i == 0 {
		p.Line(x-5*k, y-k, x+5*k, y-k, k, Ink)
	}
	if stage >= 2 {
		p.Star(x-8*k, y-4*k, 4, Gold)
	}
	if stage >= 3 {
		p.Star(x+7*k, y-6*k, 4, Cream)
	}
}

func (p Canvas) Skyline(t int, owned [9]int, selected int) {
	p.Box(16, 83, 544, 125, 5, Ink)
	p.Rect(19, 86, 538, 119, 0x82cdf0)
	p.Rect(19, 122, 538, 56, 0xb2edfa)
	p.Oval(68, 113, 19, 19, 0xfff5ae)
	for j := range 17 {
		x := 32 + j*30
		h := 18 + (j*37)%44
		p.Rect(x, 178-h, 26, h, 0x86aaca)
		p.Rect(x+5, 174-h, 17, 4, 0x86aaca)
		for a := 0; a < h-9; a += 10 {
			p.Rect(x+4, 169-a, 19, 4, 0xb8dcee)
		}
	}
	p.Rect(19, 176, 538, 25, 0x59a879)
	p.Rect(19, 193, 538, 12, 0x56607c)
	for i := range 9 {
		x := 49 + 59*i
		p.Rect(x-7, 199, 14, 2, 0xffefbc)
		n := owned[i]
		if n > 0 || i == selected {
			c := [9]int{0xd74b57, 0xf1924c, 0x64bfad, 0x7665c0, 0xffbe75, 0xf48c8b, 0x6691bf, 0x98d083, 0x9376c7}[i]
			if n == 0 {
				c = 0xadb7cc
			}
			h := 25 + 5*i + 8*n
			w := 12 + min(i*4, 11)
			y := 186 - h
			p.Box(x-w, y, w*2, h, 3, Ink)
			p.Rect(x-w+2, y+3, w*2-4, h-5, c)
			p.Rect(x+w-7, y+3, 5, h-5, 0x594361)
			for j := 0; j < (h-18)/10; j++ {
				for a := -w + 5; a < w-9; a += 9 {
					p.Rect(x+a, y+7+j*10, 6, 6, Ink)
					p.Rect(x+a+1, y+8+j*10, 4, 4, []int{0x8ddbec, Gold, Cream}[(a+j+i+60)%3])
				}
			}
			p.Box(x-6, 171, 13, 15, 2, Ink)
			p.Rect(x-4, 173, 9, 11, 0x8ac9ef)
			if i < 4 {
				for a := -w; a < w; a += 7 {
					p.Box(x+a, y-2, 7, 9, 2, []int{Cream, 0xe05942}[(a+w)/7%2])
				}
			} else {
				p.Box(x-10, y-5, 19, 6, 2, Ink)
				p.Rect(x-8, y-4, 15, 4, Gold)
			}
			if n >= 2 {
				p.Line(x+11, y, x+11, y-16, 2, Ink)
				p.Rect(x+12, y-16, 10, 6, 0xe43b43)
			}
			if n == 3 {
				p.Star(x-9, y-12, 5, Gold)
			}
		} else {
			p.Rect(x-2, 163, 5, 22, 0x733f39)
			p.Oval(x, 162, 13, 13, 0x287268)
			p.Oval(x-3, 157, 11, 11, 0x52b571)
			p.Oval(x, 152, 6, 5, 0xa1d85e)
		}
		if selected == i {
			p.Box(x-24, 186, 49, 5, 2, Gold)
		}
	}
	x := 32 + t/2%512
	p.Box(x-11, 186, 23, 10, 3, Ink)
	p.Rect(x-8, 188, 16, 5, 0xf67547)
	p.Rect(x-4, 184, 10, 5, Cream)
}
func (p Canvas) Gift(x, y, i int) {
	switch i {
	case 0:
		p.Box(x-11, y-29, 22, 29, 4, Ink)
		p.Box(x-9, y-27, 18, 22, 3, 0xa76564)
		p.Box(x-16, y-15, 32, 13, 3, Ink)
		p.Rect(x-13, y-12, 26, 7, 0xf19c6f)
	case 1:
		p.Box(x-12, y-38, 24, 38, 3, Ink)
		p.Rect(x-10, y-36, 20, 33, 0xdaf8ff)
		p.Rect(x-10, y-24, 20, 2, Ink)
		p.Rect(x-7, y-20, 3, 10, Teal)
	case 2:
		p.Box(x-13, y-24, 26, 20, 5, Ink)
		p.Rect(x-10, y-21, 19, 9, 0x9de1ff)
		p.Box(x-22, y-15, 44, 13, 4, Ink)
		p.Rect(x-19, y-13, 38, 9, 0xe95951)
		for _, d := range []int{-12, 12} {
			p.Oval(x+d, y-5, 5, 5, Ink)
			p.Oval(x+d, y-5, 2, 2, Cream)
		}
	case 3:
		p.Line(x-10, y-30, x+5, y, 7, Ink)
		p.Line(x-10, y-30, x+5, y, 4, 0xc0edff)
		p.Box(x-24, y-20, 49, 10, 4, Ink)
		p.Rect(x-22, y-18, 44, 6, Cream)
		p.Rect(x-22, y-26, 5, 10, 0x507ad7)
		for a := -2; a <= 2; a++ {
			p.Rect(x+6*a, y-17, 3, 3, Teal)
		}
	}
}

func (p Canvas) HouseScene(level int, items [4]int) {
	wall := [10]int{0xb88471, 0xf0ae84, 0xffd797, 0xe4b985, 0x8ad7bc, 0xa7bfea, 0xd39ace, 0x67c6e0, 0x69548a, 0x514774}[level]
	p.Box(16, 83, 544, 121, 5, Ink)
	p.Rect(19, 86, 538, 113, wall)
	for i := 0; i < 17; i++ {
		p.Rect(22+32*i, 86, 3, 96, 0xe3b586)
	}
	p.Rect(19, 166, 538, 35, 0x985234)
	p.Rect(19, 169, 538, 29, 0xe19b57)
	for j := range 3 {
		p.Rect(19, 176+8*j, 538, 2, 0xb76c44)
	}
	for j := 0; j < 1+level/3; j++ {
		x := 46 + j*132
		y := 95
		p.Box(x, y, 88, 61, 3, Ink)
		p.Rect(x+3, y+3, 82, 55, []int{0x739ac0, 0x77d3ed, 0x4681c2, 0x31295b}[level/3])
		p.Oval(x+59, y+22, 11, 11, Gold)
		if level < 8 {
			p.Rect(x+3, y+42, 82, 16, 0x58926c)
			for i := range 4 {
				p.Rect(x+7+i*20, y+38-i*3, 15, 18+i*3, 0x426990)
			}
		} else {
			for i := range 7 {
				p.Star(x+10+i*11, y+10+i*7%36, 2, Cream)
			}
		}
		p.Rect(x+40, y+2, 5, 55, Ink)
		p.Rect(x+3, y+27, 82, 4, Ink)
		if level >= 3 {
			p.Rect(x-6, y-2, 100, 7, 0x9a3856)
			p.Rect(x-4, y+1, 13, 55, 0xea5c5d)
		}
	}
	if level >= 2 {
		p.Oval(284, 185, 135, 12, 0x9a395c)
		p.Oval(284, 185, 120, 9, 0xee7964)
	}
	for i, slot := range items {
		if slot != 0 {
			p.Gift(85+132*(slot-1), 185, i)
		}
	}
}
func (p Canvas) BossArt(x, y, i, t int) {
	c := Jewel(i)
	p.Oval(x, y+36, 61, 9, 0x30213f)
	y += t / 22 % 2 * 3
	if i%3 == 0 {
		for d := -1; d <= 1; d++ {
			p.Oval(x+26*d, y+4*d*d, 27, 32, Ink)
			p.Oval(x+26*d, y+4*d*d, 24, 29, c)
		}
	} else if i%3 == 1 {
		p.Box(x-52, y-31, 104, 64, 7, Ink)
		p.Box(x-48, y-28, 96, 57, 5, c)
		p.Rect(x-40, y-20, 80, 9, Cream)
	} else {
		p.Oval(x, y, 47, 36, Ink)
		p.Oval(x, y, 43, 33, c)
		p.Oval(x-16, y-17, 13, 5, Cream)
	}
	switch i {
	case 0: // Splitting lava
		for _, a := range []int{-1, 1} {
			p.Line(x+a*31, y-20, x+a*39, y-5, 3, 0xff5d3a)
			p.Line(x+a*39, y-5, x+a*32, y+18, 3, Gold)
		}
	case 1:
		for _, a := range []int{-1, 1} {
			p.Box(x+a*54-10, y-32, 20, 39, 4, Ink)
			p.Rect(x+a*54-8, y-30, 16, 32, []int{0xef454a, 0x4885ca}[(a+1)/2])
			p.Rect(x+a*54-8, y-30, 16, 7, Cream)
		}
	case 2:
		for _, a := range []int{-1, 1} {
			p.Oval(x+23*a, y-30, 10, 18, Ink)
			p.Oval(x+23*a, y-30, 7, 15, Cream)
			p.Rect(x+a*23-3, y-40, 6, 14, 0xef9da4)
		}
	case 4:
		p.Oval(x, y+19, 11, 11, Ink)
		p.Oval(x, y+19, 8, 8, Gold)
		p.Line(x-5, y+17, x+6, y+21, 3, Ink)
		for _, a := range []int{-1, 1} {
			p.Rect(x+40*a-2, y+10, 5, 12, Ink)
		}
	case 5:
		for _, a := range []int{-1, 1} {
			p.Oval(x+37*a, y-8, 20, 17, c)
			p.Line(x+48*a, y+9, x+38*a, y+23, 5, Gold)
			p.Line(x+38*a, y+23, x+55*a, y+17, 5, Gold)
			p.Line(x+55*a, y+17, x+41*a, y+34, 5, Gold)
		}
	case 7:
		p.Oval(x+57, y-7, 17, 9, Ink)
		p.Oval(x+66, y-17, 8, 16, Ink)
		p.Oval(x+57, y-7, 15, 6, c)
		p.Oval(x+66, y-17, 6, 14, c)
		for j := range 3 {
			p.Rect(x-4, y-37, 6, 9, 0x89e8ff)
			p.Oval(x-12+12*j, y-40+j%2*3, 7, 4, 0x89e8ff)
		}
	case 9:
		for j := range 4 {
			p.Oval(x-32+j*22, y-20-(j*17+t/4)%31, 5, 7, 0xff8532)
		}
	case 10:
		for j := range 4 {
			p.Oval(x-33+j*22, y+17+j%2*4, 6, 5, 0xad5b39)
		}
	}
	if i == 3 || i == 11 {
		p.Leek(x, y-31, 2)
	}
	if i == 6 {
		p.Line(x-67, y+24, x+67, y-19, 6, Gold)
	}
	if i == 8 {
		p.Rect(x-4, y-28, 9, 55, 0xc34e59)
	}
	if i == 11 {
		p.Box(x-46, y+10, 92, 24, 8, Ink)
		p.Rect(x-42, y+12, 84, 13, 0xe04e48)
	}
	for _, a := range []int{-1, 1} {
		p.Box(x+a*17-6, y-5, 12, 16, 3, Ink)
		p.Rect(x+a*17-4, y-3, 4, 5, Cream)
		p.Line(x+a*9, y-4, x+a*24, y-11, 4, Ink)
	}
}

// Three side routes share the rock layout and have their own landmarks.
func (p Canvas) SecretBackdrop(i, t int) {
	p.Box(20, 124, 534, 152, 6, Ink)
	p.Box(23, 127, 528, 145, 5, []int{0x28574a, 0x504671, 0x273666}[i])
	for j := range 30 {
		x := 31 + 17*j
		p.Rect(x, 127, 17, 8+(j*17+i*15)%32, Ink)
		p.Rect(x, 256-j*11%10, 17, 16+j*11%10, Ink)
		p.Star(x+3, 149+(j*7)%68, 1+(j+t/50)%2, 0xdda1cd)
	}
	switch i {
	case 0:
		for j := range 6 {
			x := 37 + 99*j
			p.Line(x, 131, x, 161+j%2*21, 2, 0x68b364)
			p.Oval(x+3, 153, 5, 3, 0x99c860)
			p.Leek(x, 234, 2)
		}
		for j := range 10 {
			p.Oval(46+j*52, 261, 12, 6, 0x5f9a47)
		}
	case 1:
		p.Oval(285, 157, 22, 22, 0xffedac)
		p.Oval(277, 152, 6, 5, 0xe5bd86)
		for j := range 6 {
			x := 43 + j*96
			h := 17 + (j%3)*11
			p.Box(x-17, 251-h, 33, h, 2, Ink)
			p.Rect(x-15, 254-h, 29, h-6, 0xaf6842)
			p.Line(x-12, 257-h, x+12, 243, 3, 0xeeb967)
			p.Line(x-12, 243, x+12, 257-h, 3, 0xeeb967)
			if j%2 == 0 {
				p.Oval(x, 245-h, 9, 7, Cream)
				for _, d := range []int{-1, 1} {
					p.Oval(x+4*d, 238-h, 3, 9, Cream)
					p.Rect(x+4*d, 243-h, 2, 3, Ink)
				}
			}
		}
	case 2:
		for n := range 12 {
			x := 45 + n*42
			p.Line(x, 245, x+min(547-x, 67), 147+n%3*9, 4, 0x493f87)
		}
		for j := range 4 {
			x := 122 + j*104
			p.Oval(x, 163, 12+j, 12+j, []int{0xe9984d, 0x0cc193, 0xee6787, 0x7070fd}[j])
			p.Line(x-20, 168, x+20, 156, 3, Cream)
		}
	}
}
