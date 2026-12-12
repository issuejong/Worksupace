package art

// Sprite coordinates are aligned on a two-pixel grid on the play field.
var miner = []string{
	"..........#######..........",
	".......###yywwyyy###.......",
	".....##yyywyyyyyyooy##.....",
	"....#yywwyyyya####ayyo#....",
	"...#yywyyyyya#ssss#ayyo#...",
	"...#ywyyyyya#s####s#ayoo#..",
	"..#oyyyyyyya#s#ww#s#ayoo#..",
	"..#oyyyyyyyya#ssss#ayooo#..",
	"..#ooooooooooa####aooooo#..",
	".#########################.",
	".#yywwwwyyyyyyyyyyyyyyyyyo#",
	".#ooooooooooooooooooooooo#.",
	"..##########aaa##########..",
	"...#hhhhhaaaaaaaahhhhhhh#..",
	"...#hhaaaffffffffffaaahh#..",
	"...#hhhaafffffffffffffah#..",
	"..##hhhaafff##fffff##fa##..",
	".#faahhaafff#wfffff#wfaaf#.",
	".#ffaahfffff##fffff##faff#.",
	"..##aafffrrfffffffffrrfa#..",
	"....#affffffff####ffffa#...",
	".....##aaaffffffffffaa#....",
	"......##rrraaaaaaarr##.....",
	".....#crrrrrrrrrrrrrrc#....",
	"....#cc##bb#wwww#bb##cc#...",
	"....#rrw#bbybbbbbyb#wwr#...",
	"...#faar#bbbbbbbbbb#raff#..",
	"...#fff##bbddddddbb##fff#..",
	"....###.#bbbbbbbbbb#.###...",
	"........#ddddd#dddd#.......",
	".......#hhhaa###ahhh#......",
	".......#aaaaa#.#aaaa#......",
	".......######..######......",
}
var minerColors = map[byte]int{'#': Ink, 'y': 0xffcf23, 'o': 0xf48b1b, 'a': 0xc26a3c, 'h': 0x643536, 'f': 0xffd69a, 'c': 0xab3444, 'r': 0xf56143, 'w': 0xfffcec, 'd': 0x29416d, 'b': 0x397ab3, 's': 0x788093}
var mole = []string{
	"......#######......",
	"....##aaaaaaa##....",
	"...#aabbbbbbbba#...",
	"..#aabbbbbbbbbbb#..",
	".#bbbbbbbbbbbbbbb#.",
	".#b###bb###bbbbbb#.",
	"#b#www##www#bbbbbb#",
	"#b#dww##dww#bbbbbb#",
	"#bb###aa###bbbbbbb#",
	"#bbffrrffffbbbbbbb#",
	"#bffrrrrffffbbbbbb#",
	".#ffaaaaaffffbbbb#.",
	".#bfffffffffbbbb#..",
	"#pppbffffffbpppb#..",
	"#ppppbbbbbbppppb#..",
	".#w#w#bbbb#w#w##...",
	"..###.####.###.....",
}
var moleColors = map[byte]int{'#': Ink, 'a': 0xc7815b, 'b': 0x784456, 'w': 0xfffde1, 'd': 0x476782, 'f': 0xffd397, 'r': 0xfc736b, 'p': 0xf0a294}

func (p Canvas) Miner(x, floor, tool int, gold bool, tick, hit int) {
	p.Dressed(x, floor, tool, gold, tick, hit, 0)
}
func (p Canvas) Dressed(x, floor, tool int, gold bool, tick, hit, outfit int) {
	bob := tick / 26 % 2 * 2
	if hit < 12 {
		bob = 4
	}
	p.Oval(x, floor-1, 29, 4, 0x593438)
	colors := minerColors
	if outfit > 0 {
		colors = map[byte]int{}
		for k, v := range minerColors {
			colors[k] = v
		}
		switch outfit {
		case 1:
			colors['b'] = 0x343856
			colors['r'] = 0xffeed6
			colors['y'] = 0x636280
			colors['o'] = 0x232433
		case 2:
			colors['b'] = 0x803365
			colors['r'] = 0xbe2940
		case 3:
			colors['b'] = 0x93dbe8
			colors['r'] = 0xe6fffa
			colors['y'] = 0xeefbff
			colors['o'] = 0x92a8c8
			colors['s'] = 0x3afbe0
		}
	}
	p.sprite(x, floor-33+bob, 2, miner, colors)
	if outfit == 2 {
		for j := -1; j <= 1; j++ {
			p.Box(x-6+j*12, floor-74+bob+j*j*4, 12, 16-j*j*4, 3, Ink)
			p.Rect(x-4+j*12, floor-72+bob+j*j*4, 8, 14-j*j*4, Gold)
		}
		p.Box(x-19, floor-62+bob, 38, 9, 2, Ink)
		p.Rect(x-17, floor-60+bob, 34, 5, Gold)
		p.Box(x-3, floor-61+bob, 7, 7, 2, 0xfb3964)
	}
	if tick%213 > 205 {
		for _, xx := range []int{x - 2, x + 14} {
			p.Rect(xx, floor-34+bob, 4, 6, 0xffd69a)
			p.Rect(xx, floor-31+bob, 4, 2, Ink)
		}
	}
	if tool == 0 && gold {
		tool = 10
	}
	// Hand and tool travel together as the blade strikes, then recover.
	ax, ay := x+19, floor-13+bob
	dx, dy := 17, -23
	if hit < 6 {
		dx = 26
		dy = 6
	} else if hit < 11 {
		dx = 22
		dy = -6
	} else if hit < 17 {
		dx = 20
		dy = -16
	}
	if tool == 9 {
		p.Tool(x-23, floor-71, 9, 2)
	}
	p.blade(ax, ay, ax+dx, ay+dy, tool, 2)
	p.Box(ax-6, ay-5, 12, 11, 3, Ink)
	p.Box(ax-4, ay-3, 8, 7, 2, 0xffca83)
}
func (p Canvas) Tool(x, y, i, k int) { p.blade(x-6*k, y+7*k, x+3*k, y-3*k, i, k) }
func (p Canvas) blade(x, y, a, b, i, k int) {
	handle, light, metal := 0xcf783d, 0xf1ffff, 0x94b4ce
	if i == 0 {
		handle = metal
	}
	if i == 10 {
		handle = 0xf7aa22
		light = 0xfff391
		metal = 0xe5921b
	}
	p.Line(x, y, a, b, 4*k, Ink)
	p.Line(x, y, a, b, 2*k, handle)
	if i == 0 || i == 10 {
		p.Oval(a, b, 4*k, 5*k, Ink)
		p.Oval(a, b, 3*k, 4*k, metal)
		p.Oval(a-k, b-k, 2*k, 3*k, light)
		p.Line(a, b-2*k, a-k, b+k, k, metal)
		if i == 10 {
			p.Star(a+4*k, b-4*k, 2*k, Cream)
		}
	} else if i <= 4 {
		w := (4 + i) * k
		p.Box(a-w, b-6*k, 2*w, 11*k, 3*k, Ink)
		p.Box(a-w+k, b-5*k, 2*w-2*k, 9*k, 2*k, metal)
		p.Line(a-w+2*k, b-4*k, a+w-3*k, b-4*k, k, light)
		p.Line(a-2*k, b+3*k, a+2*k, b-k, k, 0x537394)
		if i == 4 {
			p.Box(a-5*k, b, 10*k, 5*k, k, 0xf38519)
			p.Rect(a, b, k, 4*k, Ink)
		}
	} else {
		main := []int{0xffba28, 0x3bd5dc, 0xf6583c, 0xa575e9, 0x64df99}[i-5]
		p.Box(a-8*k, b-5*k, 15*k, 12*k, 3*k, Ink)
		p.Box(a-7*k, b-4*k, 13*k, 10*k, 2*k, main)
		for j := -4; j <= 0; j += 2 {
			p.Rect(a+j*k, b-2*k, k, k*4, Ink)
		}
		for j := range 1 + i%2 {
			for n := range 5 {
				p.Rect(a+(4+n)*k, b+(-6+n+j*5)*k, k, (6-n)*k, Ink)
				p.Rect(a+(4+n)*k, b+(-5+n+j*5)*k, k, (4-n)*k, metal)
			}
		}
		if i == 9 {
			p.Oval(a, b, 7*k, 7*k, Ink)
			p.Oval(a, b, 6*k, 6*k, 0x47bbeb)
			p.Box(a-5*k, b-3*k, k*6, k*6, 2, main)
			p.Rect(a+2*k, b+2*k, 3*k, 2*k, main)
		}
	}
}
func (p Canvas) Friend(x, y, i, k, t int) {
	bob := (t / 16) % 2 * k
	y += bob
	if i == 1 {
		p.sprite(x, y, k, mole, moleColors)
		return
	}
	skin := []int{0, 0, 0xffcb8c, 0xffd6ae, 0xec985b, 0xa2bbd6, 0x79bf59, 0xed6576, 0xfcc78c, 0xf48542}[i]
	hat := []int{0, 0, 0x54c977, 0x993c32, 0x324574, 0x80e5ef, 0xfff2ce, 0xfb8890, Gold, 0xef4249}[i]
	if i == 8 && k == 2 {
		p.Friend(x-25, y+5, 8, 1, t)
		p.Friend(x+24, y+5, 8, 1, t)
	}
	p.Box(x-8*k, y-7*k, 16*k, 16*k, 5*k, Ink)
	p.Box(x-7*k, y-6*k, 14*k, 14*k, 4*k, skin)
	if i == 6 || i == 7 {
		p.Oval(x-6*k, y+3*k, 5*k, 4*k, Ink)
		p.Oval(x-6*k, y+3*k, 4*k, 3*k, skin)
		for j := -2; j <= 2; j++ {
			p.Oval(x+3*j*k, y+7*k, 2*k, 2*k, Ink)
			p.Oval(x+3*j*k, y+7*k, k, k, skin)
		}
		if i == 6 {
			for j := range 3 {
				p.Box(x+(5+j)*k, y+(-6+j*3)*k, 3*k, 3*k, k, 0xf79c27)
			}
		}
	} else {
		p.Rect(x-5*k, y+4*k, 10*k, 4*k, hat)
	}
	p.Box(x-8*k, y-9*k, 16*k, 6*k, 2*k, Ink)
	p.Box(x-7*k, y-8*k, 14*k, 4*k, 2*k, hat)
	p.Rect(x-9*k, y-5*k, 14*k, k, Ink)
	if i == 5 {
		p.Rect(x-k, y-12*k, 2*k, 4*k, Ink)
		p.Rect(x-k, y-12*k, 2*k, 2*k, 0xe3503d)
		p.Rect(x-6*k, y-2*k, 12*k, 5*k, Ink)
	}
	for _, xx := range []int{x - 5*k, x + k} {
		c := Ink
		if i == 5 {
			c = hat
		}
		p.Rect(xx, y-k, 2*k, 3*k, c)
	}
	if i == 3 || i == 4 {
		p.Rect(x-4*k, y+2*k, 6*k, k, Ink)
	}
	if i == 9 {
		p.Box(x+3*k, y+1*k, k*7, k*7, 1, 0x925134)
		p.Rect(x+5*k, y+k, k*2, 3*k, Paper)
	}
}
func (p Canvas) Item(x, y, i, k int) {
	color := []int{0xf54a46, 0xffedae, 0xf97332, 0x65b3e9, 0xf3a356, 0x723c39, 0xfffdf0, 0x72d786, Gold, 0xd6823d}[i]
	box := func(dx, dy, w, h int) {
		p.Box(x+dx*k, y+dy*k, w*k, h*k, 2*k, Ink)
		p.Box(x+(dx+1)*k, y+(dy+1)*k, (w-2)*k, (h-2)*k, k, color)
	}
	switch i {
	case 0:
		box(-5, -7, 10, 13)
		box(-8, -1, 5, 6)
		p.Rect(x-5*k, y+4*k, 10*k, 3*k, Ink)
		p.Rect(x-4*k, y+4*k, 8*k, 2*k, Cream)
		for j := -3; j < 4; j += 2 {
			p.Rect(x+j*k, y-6*k, k, 3*k, 0xff9c64)
		}
	case 1, 2, 4:
		box(-8, -5, 16, 11)
		if i == 1 {
			for _, j := range []int{-6, 6} {
				p.Line(x+j*k, y-3*k, x, y+k, k, Brown)
			}
			p.Rect(x-k, y, 2*k, 2*k, 0xf45742)
		} else {
			p.Rect(x+3*k, y-3*k, k, 7*k, Brown)
			p.Star(x-2*k, y, k*3, Cream)
		}
	case 3, 7:
		box(-6, -7, 12, 14)
		p.Rect(x-5*k, y-6*k, 10*k, 4*k, Cream)
		p.Rect(x-4*k, y+2*k, 8*k, k, Ink)
	case 5:
		for j := -1; j <= 1; j++ {
			box(j*4-4, -6+abs(j)*3, 8, 10)
		}
		p.Rect(x-3*k, y, 6*k, 4*k, color)
	case 6:
		box(-6, -6, 12, 11)
		p.Rect(x-4*k, y+3*k, k*3, k*4, color)
		p.Rect(x+1*k, y+3*k, k*3, k*4, color)
	case 8:
		p.Line(x-5*k, y+5*k, x+3*k, y-3*k, 4*k, Ink)
		p.Line(x-5*k, y+5*k, x+3*k, y-3*k, 2*k, Gold)
		p.Oval(x+3*k, y-3*k, 5*k, 5*k, Ink)
		p.Oval(x+3*k, y-3*k, 4*k, 4*k, Gold)
		p.Oval(x+5*k, y-4*k, 3*k, 3*k, Ink)
		p.Rect(x-4*k, y+4*k, k*3, k*3, Gold)
	case 9:
		box(-5, -8, 10, 10)
		p.Rect(x-3*k, y-6*k, 6*k, 6*k, Ink)
		box(-8, -2, 16, 10)
		for j := -5; j <= 5; j += 3 {
			p.Rect(x+j*k, y, 1*k, 6*k, Paper)
		}
	}
}
