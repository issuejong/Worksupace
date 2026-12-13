package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
	"math"
)

func (c *Controller) bossEffect(prev game.BossRound) {
	r := c.S.L.Duel
	if r.Hits > prev.Hits {
		c.Impact = c.Tick + 10
		c.feedback(8)
	} else if r.Misses > prev.Misses {
		c.feedback(9)
	}
}
func (c *Controller) bossEnd(now int64) {
	if c.Menu == "hub" && c.Tab == boss {
		c.NoticeEnd = 0
		if c.S.L.Result > 0 {
			c.feedback(7)
		} else {
			c.feedback(9)
		}
	}
	c.Save(now)
}
func (c *Controller) PlayBoss(key int, now int64) {
	if !c.BossPlaying() || c.ReadError {
		return
	}
	prev := c.S.L.Duel
	if !c.S.BossInput(key) {
		return
	}
	r := c.S.L.Duel
	if c.S.L.Boss == 0 {
		c.bossEnd(now)
		return
	}
	if r.Hits == prev.Hits && r.Misses == prev.Misses {
		c.feedback(10)
	}
	c.bossEffect(prev)
}
func (c *Controller) PrimaryBossKey() int {
	switch c.S.L.Boss - 1 {
	case game.Stone, game.Cake, game.Sun:
		return 0
	case game.Orbit:
		return 2
	case game.Soup:
		return 3
	}
	return -1
}
func (c *Controller) Direction(right bool) int {
	switch c.S.L.Boss - 1 {
	case game.Magnet, game.Orbit, game.Sun:
		if right {
			return 1
		}
		return 0
	case game.Storm:
		lane := c.S.L.Duel.Lane
		if lane == 0 {
			lane = 2
		}
		if right {
			return min(2, lane)
		}
		return max(0, lane-2)
	}
	return -1
}

const (
	mint  = 0x86ffc1
	coral = 0xff8577
	frost = 0xbde8ff
)

func (v *View) bossPanel() string {
	s := v.S
	l := &s.L
	i := v.Pick
	if l.Boss != 0 {
		return v.match(l.Boss - 1)
	}
	title := fmt.Sprintf("%02d / 12    %s    ·    %s", i+1, game.Sites[i].Name, game.BossNames[i])
	v.arrow(21, 85, 534, title)
	v.Box(20, 121, 536, 132, 6, Ink)
	v.backdrop(i, 23, 124, 181, 126)
	v.BossArt(114, 188, i, v.Tick)
	rule := game.Rules[i]
	v.Print(220, 136, Gold, Bold, 1, rule.Game)
	v.Right(537, 137, frost, Small, "제한 시간 20초")
	v.Print(220, 160, Cream, Normal, 1, rule.Hint)
	v.Rect(220, 182, 315, 1, 0x674766)
	record := "기록 없음"
	if l.PracticeBest[i] > 0 {
		record = fmt.Sprintf("%.2f초", float64(l.PracticeBest[i])/1000)
	}
	v.Print(220, 195, mint, Normal, 1, "연습 최고 기록   "+record)
	info := "연습은 자동 피해와 보상 없이 진행해요."
	label := "정식 도전"
	open := s.BossOpen(i) && !l.Cleared(i)
	if !open {
		label = "해당 광산 매출 60%에서 개방"
	}
	if l.Cleared(i) {
		label = "정식 돌파 완료"
	}
	if l.Result == i+1 {
		if l.Duel.Practice {
			info = fmt.Sprintf("연습 성공!   %.2f초  ·  실수 %d회", float64(l.Duel.TimeMS)/1000, l.Duel.Misses)
		} else {
			info = "돌파! 희귀 장비, 알 1개와 부품 10개 획득"
		}
	} else if l.Result == -(i + 1) {
		info = "시간 초과! 횟수 제한 없이 다시 도전하세요."
	}
	v.Print(220, 220, Cream, Normal, 1, info)
	v.btn(20, 265, 231, 43, "do:practice", "자유 연습", 3)
	k := 4
	if open {
		k = 2
	}
	v.btn(258, 265, 298, 43, "do:startBoss", label, k)
	return "좌우 화살표로 보스를 골라요. 아직 가지 않은 지역도 연습할 수 있어요."
}
func (v *View) backdrop(i, x, y, w, h int) {
	col := [12]int{0x723836, 0x2c4966, 0x524179, 0x704535, 0x523652, 0x394070, 0x244f66, 0x256075, 0x643c49, 0x823d38, 0x543b78, 0x573b43}[i]
	v.Box(x, y, w, h, 4, col)
	for j := range 22 {
		c := 0xefd69b
		if j%2 == 0 {
			c = 0xaf93ac
		}
		v.Star(x+8+(j*67)%(w-16), y+10+(j*37)%(h-20), 1+(j+v.Tick/35)%2, c)
	}
}
func (v *View) match(i int) string {
	l := &v.S.L
	r := &l.Duel
	title := "도전"
	if r.Practice {
		title = "연습"
	}
	v.Print(23, 93, Brown, Bold, 1, title+"  ·  "+game.Rules[i].Game)
	v.meter(189, 94, 185, int(math.Ceil(l.BossHP)), 100)
	v.Print(382, 93, Teal, Bold, 1, fmt.Sprintf("%d", int(math.Ceil(l.BossHP))))
	left := l.Deadline - l.Now
	color := Ink
	if left <= 5000 {
		color = 0xb52e38
	}
	v.Right(475, 93, color, Bold, fmt.Sprintf("%.1f초", float64(left)/1000))
	v.btn(484, 84, 71, 30, "do:endBoss", "그만", 0)
	v.Box(20, 119, 536, 141, 6, Ink)
	v.backdrop(i, 23, 122, 157, 135)
	bx := 101
	if v.Impact > v.Tick {
		if !v.S.Still {
			bx += 4 - 8*(v.Tick%2)
		}
		v.Star(45, 202, 7, Gold)
		v.Star(152, 160, 6, Cream)
	}
	v.BossArt(bx, 184, i, v.Tick)
	if !r.Practice {
		v.Box(30, 126, 143, 17, 4, Ink)
		v.Center(101, 130, Cream, Small, fmt.Sprintf("자동 피해 %.1f / 초", v.S.BossDPS()))
	}
	info := game.BossNames[i]
	if r.Flash > l.Now {
		info = r.Message
	}
	v.Box(28, 230, 147, 22, 4, Ink)
	v.Center(101, 236, Gold, Bold, info)
	v.Box(187, 122, 366, 135, 5, 0x29263f)
	labels := v.playField(i)
	for j, label := range labels {
		x := 20 + 540*j/len(labels)
		width := 540*(j+1)/len(labels) - 540*j/len(labels) - 5
		k := 3
		if len(labels) == 1 || i == game.Soup && j == 3 || i == game.Orbit && j == 2 {
			k = 2
		}
		if !l.BossChoice(j) || (i == game.Sun && r.Heat == 0 && r.Next-l.Now > 320) {
			k = 4
		}
		if i == game.Storm && r.Lane == j+1 {
			k = 1
		}
		if len(labels) == 1 {
			label += "   ·   Space"
		} else if len(labels) < 5 && i != game.Vault {
			label = num(j+1) + "   " + label
		}
		v.btn(x, 268, width, 42, "do:bossKey"+num(j), label, k)
	}
	return game.Rules[i].Hint
}
func (v *View) control(j, x, y, w, h int) { v.zone(x, y, w, h, "do:bossKey"+num(j)) }
func (v *View) playField(i int) []string {
	l := &v.S.L
	r := &l.Duel
	ms := l.ElapsedRound()
	switch i {
	case game.Stone:
		v.Center(370, 139, Cream, Bold, "압력계")
		v.Box(214, 177, 312, 27, 4, 0xa04747)
		v.Rect(310, 177, 120, 27, 0x3fbd91)
		v.Rect(355, 177, 30, 27, Gold)
		x := 220 + 3*l.Needle()
		v.Box(x-5, 167, 10, 47, 3, Ink)
		v.Rect(x-2, 169, 4, 42, Cream)
		for j := range 11 {
			v.Rect(220+j*30, 204, 1, 5, frost)
		}
		msg := "바늘 한 번 통과에 한 번만!"
		if r.LastWindow == 1+int(ms/900) {
			msg = "다음 통과를 기다려요"
		}
		v.Center(370, 229, mint, Normal, msg)
		v.control(0, 187, 122, 366, 135)
		return []string{"내려치기"}
	case game.Magnet:
		v.Center(246, 134, Gold, Bold, "현재 자석")
		v.Center(410, 134, Cream, Bold, "다음 자석")
		for j := range 4 {
			x := 246 + j*82
			k := r.Pole(j)
			y := 177
			size := 23
			if j == 0 {
				size = 30
				y = 174
				v.Box(x-size-4, y-4, size*2+8, 68, 5, Gold)
			}
			v.Box(x-size, y, size*2, size*2, 4, []int{0xd4434e, 0x398be9}[k])
			v.Print(x-7, y+size-11, Cream, Bold, 2, []string{"N", "S"}[k])
		}
		v.Outline(284, 197, Gold, Ink, Bold, 1, "<")
		return []string{"N 극", "S 극"}
	case game.Cake:
		held := int64(0)
		if r.Stretch > 0 {
			held = l.Now - r.Stretch + 1
		}
		v.Box(212, 151, 308, 13, 3, 0x605068)
		v.Rect(366, 151, 132, 13, 0x34b98d)
		v.Rect(410, 151, 44, 13, Gold)
		x := 212 + int(held*22/100)
		v.Rect(x-2, 143, 5, 28, Cream)
		v.Box(216, 190, 36+x-212, 24, 9, Cream)
		v.Oval(231, 202, 20, 25, 0xffdfbf)
		v.Oval(x+23, 202, 20, 25, 0xffedd1)
		for _, d := range []int{-1, 1} {
			v.Rect(x+22+d*7, 198, 4, 6, Ink)
		}
		if r.Stretch == 0 {
			return []string{"떡 늘리기"}
		}
		return []string{"지금 놓기"}
	case game.Roots:
		for j := range 4 {
			x := 237 + j*88
			v.Oval(x, 209, 34, 10, 0x705145)
			v.Oval(x, 207, 30, 7, 0x110f23)
			if j == l.Root() && r.LastWindow != 1+int(ms/1100) {
				v.Leek(x, 182, 2)
				v.Star(x+21, 163, 5, Gold)
			}
			v.Center(x, 231, Cream, Bold, num(j+1))
			v.control(j, x-39, 128, 80, 124)
		}
		return []string{"왼쪽", "가운데 왼쪽", "가운데 오른쪽", "오른쪽"}
	case game.Vault:
		msg := "숫자를 순서대로 입력하세요"
		if r.Revealing(l.Now) {
			msg = "암호를 기억하세요!"
		}
		v.Center(370, 139, Gold, Bold, msg)
		for j := 0; j < r.Length(); j++ {
			x := 370 + 70*j - 35*(r.Length()-1)
			c := 0x544d6b
			str := "?"
			if j < r.Step || r.Revealing(l.Now) {
				c = Teal
				str = num(1 + r.Digit(j))
			}
			v.Box(x-27, 166, 54, 56, 4, c)
			v.Print(x-7, 182, Cream, Bold, 2, str)
		}
		if r.Revealing(l.Now) {
			v.meter(241, 233, 258, int(1600-l.Now+r.Changed), 1600)
		}
		return []string{"1", "2", "3", "4"}
	case game.Storm:
		wave := int(ms / game.BoltMS)
		for j := range 3 {
			x := 254 + 116*j
			safe := j == r.SafeLane(wave)
			col := 0x664361
			if safe {
				col = 0x266055
			}
			v.Box(x-52, 130, 104, 115, 5, col)
			if !safe {
				for d := -1; d <= 1; d++ {
					v.Oval(x+17*d, 155+5*d*d, 18, 13, 0xb194ca)
				}
				y := 175 + int(ms%game.BoltMS*40/game.BoltMS)
				v.Line(x, 169, x-9, y, 4, Gold)
				v.Line(x-9, y, x+6, y-3, 4, Gold)
				v.Line(x+6, y-3, x-1, y+13, 4, Gold)
			} else {
				v.Center(x, 151, mint, Bold, "안전")
				v.Star(x, 178, 5, Gold)
			}
			if r.Lane == j+1 {
				v.Friend(x, 214, 1, 2, v.Tick)
			}
			v.control(j, x-52, 130, 104, 115)
		}
		v.meter(230, 244, 282, int(ms%game.BoltMS), int(game.BoltMS))
		return []string{"왼쪽", "가운데", "오른쪽"}
	case game.Orbit:
		v.Oval(366, 189, 56, 56, 0x786497)
		v.Oval(366, 189, 53, 53, 0x29263f)
		v.Orb(366, 189, 6, 25)
		for j, d := range [8][2]int{{0, -54}, {38, -38}, {54, 0}, {38, 38}, {0, 54}, {-38, 38}, {-54, 0}, {-38, -38}} {
			x, y := 366+d[0], 189+d[1]
			v.Oval(x, y, 6, 6, 0x8275a6)
			if j == r.RingGoal() {
				v.Oval(x, y, 11, 11, mint)
				v.Oval(x, y, 8, 8, Ink)
			}
			if j == r.Star {
				v.Star(x, y, 7, Gold)
			}
		}
		v.Center(245, 172, mint, Bold, "빈 고리")
		v.Center(489, 172, Gold, Bold, "노란 별")
		v.Oval(245, 202, 10, 10, mint)
		v.Oval(245, 202, 6, 6, Ink)
		v.Star(489, 202, 8, Gold)
		return []string{"왼쪽 회전", "오른쪽 회전", "고정"}
	case game.Whale:
		v.Center(370, 139, frost, Bold, fmt.Sprintf("탐색 범위   %d ~ %d", r.Low+1, r.High+1))
		for j := 0; j < 8; j++ {
			x := 219 + j*43
			c := 0x81d8ef
			if j < r.Low || j > r.High {
				c = 0x524867
			}
			v.Box(x-18, 179, 36, 47, 6, c)
			v.Center(x, 197, Ink, Bold, num(j+1))
			if j+1 == r.LastGuess {
				arrow := "→"
				if j > r.High {
					arrow = "←"
				}
				v.Center(x, 163, Gold, Bold, arrow)
			}
			v.control(j, x-20, 169, 42, 67)
		}
		return []string{"1", "2", "3", "4", "5", "6", "7", "8"}
	case game.Parcel:
		a, b := r.Stamps()
		v.Box(241, 140, 260, 99, 3, 0xbb7c43)
		v.Rect(244, 144, 254, 89, 0xe5b06d)
		v.Rect(356, 141, 25, 94, 0xcca065)
		for j, n := range []int{a, b} {
			x := 276 + j*120
			v.Box(x, 157, 66, 65, 3, Cream)
			v.Rect(x+5, 162, 56, 55, []int{Teal, 0xab3d61}[j])
			v.Print(x+25, 177, Cream, Bold, 2, num(n))
		}
		v.Print(361, 177, Ink, Bold, 2, "+")
		return []string{num(r.Postage(0)) + "원", num(r.Postage(1)) + "원", num(r.Postage(2)) + "원"}
	case game.Sun:
		msg := fmt.Sprintf("온도   %d / 100", r.Heat)
		if r.Heat == 0 && r.Misses > 0 && r.Next-l.Now > 320 {
			msg = "과열! 식히는 중"
		}
		v.Center(370, 141, Gold, Bold, msg)
		for j := range 20 {
			c := 0x5b516b
			if j*5 < r.Heat {
				c = Gold
				if j >= 12 {
					c = coral
				}
			}
			v.Box(211+16*j, 172, 13, 35, 2, c)
		}
		v.Center(370, 227, Cream, Normal, "가열 +24    냉각 -45    65~99도 강타!")
		return []string{"가열", "냉각"}
	case game.Cheese:
		for j := range 6 {
			x := 219 + 60*j
			visible := r.First == j+1 || r.Second == j+1 || r.Cards&(1<<j) != 0
			c := 0x525276
			if visible {
				c = Teal
			}
			v.Box(x-25, 153, 50, 75, 6, c)
			if visible {
				switch r.Card(j) {
				case 0:
					v.Coin(x, 192, 2)
				case 1:
					v.Leek(x, 191, 2)
				case 2:
					v.Crystal(x, 191, 4, 2)
				}
			} else {
				v.Center(x, 185, frost, Bold, "?")
			}
			v.Center(x, 235, Cream, Small, num(j+1))
			v.control(j, x-24, 147, 48, 96)
		}
		return []string{"1", "2", "3", "4", "5", "6"}
	case game.Soup:
		v.Center(370, 140, Gold, Bold, "오늘의 주문")
		for j := 0; j < r.Length(); j++ {
			x := 370 + 80*j - 40*(r.Length()-1)
			c := 0x565575
			if j < r.Step {
				c = Teal
			} else if j == r.Step {
				c = 0xb67b47
			}
			v.Box(x-35, 166, 70, 72, 5, c)
			switch r.Recipe(j) {
			case 0:
				v.Leek(x, 189, 1)
			case 1:
				v.Oval(x, 189, 13, 16, Cream)
				v.Oval(x, 189, 8, 8, Gold)
			case 2:
				v.Box(x-15, 178, 30, 22, 2, 0xffe1bd)
				v.Rect(x-14, 193, 28, 6, 0xc29782)
			}
			v.Center(x, 216, Cream, Bold, []string{"대파", "달걀", "두부"}[r.Recipe(j)])
		}
		return []string{"대파", "달걀", "두부", "완성"}
	}
	return nil
}

func (c *Controller) BrowsingBoss() bool { return c.Menu == "hub" && c.Tab == boss && c.S.L.Boss == 0 }
