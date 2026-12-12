package ui

import (
	"fmt"
	"image"
	"math/bits"
	"strings"

	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

type target struct {
	bounds image.Rectangle
	action string
}
type View struct {
	Hub
	miniCanvas Canvas
	Page       int
	Profit     float64
	Canvas
	S                          *game.State
	Tick, X, Y, Hit            int
	Menu, Toast, Build, Update string
	ToastUntil, Index          int
	Amount                     int64
	Offline                    game.Away
	SaveError, ReadError       bool
	targets                    []target
}

func Make(s *game.State) *View { return &View{Canvas: NewScreen(), S: s, Hit: -90, Index: -1} }
func NewScreen() Canvas        { return New(Width, ScreenHeight) }
func (v *View) HitTest(x, y int) string {
	for i := len(v.targets) - 1; i >= 0; i-- {
		if image.Pt(x, y).In(v.targets[i].bounds) {
			return v.targets[i].action
		}
	}
	return ""
}
func (v *View) zone(x, y, w, h int, a string) bool {
	b := image.Rect(x, y, x+w, y+h)
	v.targets = append(v.targets, target{b, a})
	return image.Pt(v.X, v.Y).In(b)
}
func comma(n int64) string {
	if n < 0 {
		return "-" + comma(-n)
	}
	s := fmt.Sprint(n)
	for i := len(s) - 3; i > 0; i -= 3 {
		s = s[:i] + "," + s[i:]
	}
	return s
}
func won(n int64) string { return comma(n) + "원" }
func short(n int64) string {
	unit, word := int64(10000), "만"
	if n >= 100000000 {
		unit = 100000000
		word = "억"
	}
	if n < unit {
		return won(n)
	}
	frac := strings.TrimRight(fmt.Sprintf("%02d", n%unit*100/unit), "0")
	if frac != "" {
		frac = "." + frac
	}
	return comma(n/unit) + frac + word + " 원"
}
func duration(ms int64) string {
	if ms >= 3600000 {
		return fmt.Sprintf("%d시간 %02d분", ms/3600000, ms/60000%60)
	}
	return fmt.Sprintf("%02d분 %02d초", ms/60000, ms/1000%60)
}
func (v *View) Notify(msg string) { v.Toast = msg; v.ToastUntil = v.Tick + 142 }
func (v *View) btn(x, y, w, h int, a, text string, kind int) {
	over := v.zone(x, y, w, h, a)
	pal := [][3]int{{0xffda88, Cream, 0xd18a49}, {0x59cc97, 0x97ed99, 0x239077}, {0xffc62e, 0xffed79, 0xdd712d}, {0xb4def5, 0xe4ffff, 0x7095bc}, {0x465479, 0x6c7c96, 0x26334c}}[kind]
	if over {
		pal[0] = pal[1]
		y--
	}
	v.Frame(x, y, w, h, pal[0], pal[1], pal[2])
	c := Ink
	if kind == 4 {
		c = Cream
	}
	v.Center(x+w/2, y+(h-11)/2-1, c, Bold, text)
}
func (v *View) stats() {
	s := v.S
	v.zone(11, 11, 194, 62, "stats")
	v.Frame(11, 11, 194, 62, 0x3a2b3c, 0x825646, 0x221b30)
	v.Coin(33, 32, 2)
	str := short(s.Money())
	if s.Mine.Active {
		str = v.money(s.Mine.Cash)
	}
	k := 2
	if Measure(Bold, str)*2 > 145 {
		k = 1
	}
	v.Print(54, 32-5*k, Gold, Bold, k, str)
	p, q := s.RatesNow()
	tap, auto := v.money(p*float64(s.Burst())), v.money(q*float64(s.Burst()))
	v.Print(21, 53, 0xf7da99, Small, 1, "한 삽")
	v.Print(49, 53, Cream, Small, 1, tap)
	v.Print(114, 53, 0xb2f5be, Small, 1, "초당")
	v.Right(195, 53, Cream, Small, auto)
	v.btn(212, 11, 66, 36, "map", "지역 지도", 3)
	for i, action := range []string{"crew", "settings"} {
		x := 284 + 42*i
		y := 11
		if v.zone(x, y, 36, 36, action) {
			y--
		}
		v.Panel(x, y, 36, 36)
		if i == 0 {
			v.Friend(x+18, y+17, max(1, s.Helpers), 1, v.Tick)
			if s.Mine.Active && s.Mine.Tickets() > 0 {
				v.Box(x+23, y-3, 17, 14, 3, 0xf35539)
				v.Center(x+32, y, Cream, Small, fmt.Sprint(s.Mine.Tickets()))
			}
		} else {
			for _, a := range [][2]int{{8, 0}, {6, 6}, {0, 8}, {-6, 6}, {-8, 0}, {-6, -6}, {0, -8}, {6, -6}} {
				v.Rect(x+15+a[0], y+14+a[1], 6, 6, Ink)
			}
			v.Oval(x+18, y+17, 9, 9, Ink)
			v.Oval(x+18, y+17, 5, 5, Cream)
			v.Oval(x+18, y+17, 3, 3, 0x866351)
		}
	}
}
func (v *View) shop() {
	s := v.S
	v.Rect(Field, 0, Width-Field, Height, Ink)
	v.Rect(Field+3, 0, Width-Field-3, Height, 0x8e4e37)
	for i := range 9 {
		y := i * 42
		v.Rect(Field+3, y, 200, 3, 0x613336)
		v.Rect(Field+4, y+3, 200, 3, 0xc97942)
		for j := range 6 {
			v.Rect(Field+5+(i*51+j*39)%190, y+9+5*j, 19, 2, 0xa75e39)
		}
	}
	v.Rect(Field+3, 0, 2, Height, 0xdf8c49)
	title := "땅 파서 돈 벌기"
	x := (Field+Width)/2 - Measure(Bold, title)
	v.Print(x, 17, Ink, Bold, 2, title)
	v.Outline(x, 14, Gold, Ink, Bold, 2, title)
	v.Star(x-8, 16, 3, Cream)
	v.Star(Width-x+Field+7, 31, 3, Gold)
	if s.Mine.Active {
		v.upgrade(false, 49)
		v.upgrade(true, 175)
	} else if s.Done() {
		v.Panel(386, 53, 179, 237)
		if s.Home {
			v.Leek(475, 108, 3)
			v.Center(475, 163, Teal, Bold, "심부름 완료!")
			v.Center(475, 189, Brown, Normal, duration(s.TimeMS))
			v.btn(399, 230, 153, 38, "home", "맨틀로 출발", 1)
		} else {
			v.Leek(475, 108, 3)
			v.Center(475, 160, Brown, Bold, "지하 1,000m 청과점")
			v.Center(475, 189, Ink, Normal, "대파 한 단  2,000만 원")
			v.btn(399, 230, 153, 38, "market", "장보기", 1)
		}
	} else {
		v.offer(false, 49)
		v.offer(true, 175)
	}
	if s.Mine.Active {
		v.btn(386, 302, 86, 45, "survey", "광맥 탐사", 2)
		v.btn(479, 302, 86, 45, "museum", "수집 도감", 0)
		return
	}
	for i, label := range []string{"보관함", "도감"} {
		x := 386 + i*93
		act := []string{"bag", "book"}[i]
		if i == 0 && s.Pending != 0 {
			label += fmt.Sprintf(" %d", game.Count(s.Pending))
		}
		v.btn(x, 302, 86, 45, act, "", 0)
		v.Print(x+34, 318, Ink, Bold, 1, label)
		if i == 0 {
			v.Box(x+10, 313, 19, 19, 3, Ink)
			v.Box(x+12, 315, 15, 15, 2, 0xc06d35)
			v.Rect(x+14, 312, 11, 4, Ink)
			v.Rect(x+12, 318, 15, 4, 0xf09b3d)
			v.Rect(x+17, 320, 5, 5, Gold)
		} else {
			v.Box(x+11, 312, 17, 21, 2, Ink)
			v.Rect(x+13, 315, 12, 16, Cream)
			v.Rect(x+13, 314, 13, 14, 0x3d9384)
			v.Rect(x+14, 314, 2, 14, 0x61c897)
			v.Star(x+21, 321, 3, Gold)
		}
	}
}
func (v *View) offer(hire bool, y int) {
	s := v.S
	level, names, cost, power, tag, act, verb, unit := s.Tool, game.Tools, game.ToolCost, game.Power, "도구 강화", "tool", "구매", "삽"
	if hire {
		level, names, cost, power, tag, act, verb, unit = s.Helpers, game.Crew, game.HireCost, game.Auto, "동료 고용", "hire", "고용", "초"
	}
	i := min(9, level+1)
	x := 386
	v.Panel(x, y, 179, 119)
	v.Box(x+9, y+9, 51, 52, 4, 0xc3834a)
	v.Box(x+10, y+11, 49, 49, 3, 0xf4cc82)
	v.Box(x+12, y+12, 45, 45, 3, 0xffdf96)
	if hire {
		if i == 8 {
			for j := -1; j <= 1; j++ {
				v.Friend(x+34+j*14, y+32+j*j*6, i, 1, v.Tick)
			}
		} else {
			v.Friend(x+34, y+35, i, 2, v.Tick)
		}
	} else {
		v.Tool(x+34, y+34, i, 2)
	}
	v.Print(x+68, y+12, Brown, Small, 1, tag)
	v.Right(x+168, y+12, 0x92533a, Small, fmt.Sprintf("%d/9", level))
	v.Print(x+68, y+28, Ink, Bold, 1, names[i])
	v.Print(x+68, y+46, Teal, Small, 1, fmt.Sprintf("작업 %d → %d /%s", power[level], power[i], unit))
	if level == 9 {
		v.Center(x+90, y+82, Brown, Bold, "최고 단계")
		return
	}
	missing := cost[i] - s.Money()
	kind := 2
	if hire {
		kind = 1
	}
	label := verb + "  " + won(cost[i])
	if missing > 0 {
		label = won(cost[i])
		kind = 0
		act = "locked"
	}
	if s.L.Batch > 0 && missing <= 0 {
		label = v.multiLabel(hire)
	}
	v.btn(x+9, y+66, 161, 31, act, label, kind)
	if missing > 0 {
		v.Center(x+90, y+102, 0x8b4935, Small, won(missing)+" 부족")
	} else {
		v.Center(x+90, y+102, Teal, Small, "지금 "+verb+" 가능!")
	}
}
func (v *View) depth() {
	s := v.S
	l := s.Layer()
	d := s.Depth()
	v.Frame(12, 299, 350, 49, 0x3a2b3c, 0x825646, 0x221b30)
	v.Line(28, 310, 28, 324, 2, 0xf1d588)
	v.Rect(29, 310, 11, 8, 0xff7651)
	v.Rect(29, 310, 8, 2, 0xffbd73)
	v.Print(46, 311, Cream, Bold, 1, l.Name)
	v.Print(51+Measure(Bold, l.Name), 311, Gold, Bold, 1, fmt.Sprintf("%.1fm", d))
	next := "청과점"
	if s.Zone() < 4 {
		next = game.Layers[s.Zone()+1].Name
	}
	left := fmt.Sprintf("%s까지 %.1fm", next, float64(l.End)-d)
	if s.Done() {
		left = "청과점 도착!"
	}
	v.Right(349, 313, Paper, Small, left)
	v.Box(24, 329, 326, 9, 2, 0x20192b)
	w := int(322 * (d - float64(l.Start)) / float64(l.End-l.Start))
	v.Rect(26, 331, w, 5, 0x57c683)
	v.Rect(26, 331, w, 2, 0xaffe79)
	for i := l.Start + 10; i < l.End; i += 10 {
		v.Rect(26+int(322*(i-l.Start)/(l.End-l.Start)), 332, 1, 4, 0x91735e)
	}
	v.Box(24+w, 328, 6, 11, 1, Gold)
}
func (v *View) field() {
	s := v.S
	t := v.Tick
	if s.Mine.Active {
		v.siteField()
		return
	}
	hit := v.hitAge()
	shake := 0
	if hit < 6 && !s.Still {
		shake = hit%3 - 1
	}
	v.World(s.Zone(), t, s.Depth())
	v.zone(0, 0, Field, Height, "dig")
	if s.Home || s.Done() {
		v.zone(0, 0, Field, Height, "market")
	}
	if s.Helpers > 0 {
		v.Oval(275, 221, 23, 4, 0x5d3735)
		v.Friend(275, 201, s.Helpers, 2, t)
		if t%45 < 24 && !s.Done() {
			v.Coin(274, 170-t%45, 1)
		}
	}
	if s.Work > 0 {
		v.Line(209, 224, 217, 232, 3, Ink)
		v.Line(217, 232, 205, 237, 3, Ink)
		v.Line(205, 237, 208, 244, 2, Ink)
		v.Line(217, 232, 230, 230, 2, Ink)
	}
	v.Dressed(179+shake, 222, s.Tool, s.Golden, t, hit, s.L.Outfit)
	if hit < 27 {
		for j := range 5 + min(s.Tool, 4) {
			dir := 1
			if j%2 == 0 {
				dir = -1
			}
			x := 219 + dir*hit*(1+j%4)/2
			y := 222 - hit*(24-hit)*(2+j%4)/18
			v.Box(x, y, 4+j%3, 5, 1, []int{Brown, 0xd7873b, 0x7b3640}[j%3])
		}
		v.Coin(217+hit, 183-hit*2, 1)
	}
	if hit < 40 && v.Amount > 0 {
		v.Outline(193, 140-hit/2, Gold, Ink, Bold, 1, "+"+short(v.Amount))
	}
	if s.Work == 0 {
		v.Panel(73, 82, 226, 58)
		for i := range 9 {
			v.Rect(126+i, 139+i, 14-i, 1, Ink)
			v.Rect(127+i, 137+i, 11-i, 1, Cream)
		}
		v.Center(186, 94, Brown, Small, "엄마   ·   대파 좀 사 오렴!")
		v.Center(186, 113, Ink, Bold, "땅을 파 봐라. 돈이 나오나.")
	} else if v.ToastUntil > t {
		w := min(355, Measure(Bold, v.Toast)+24)
		v.Panel(187-w/2, 82, w, 34)
		v.Center(187, 93, Ink, Bold, v.Toast)
	}
	if s.Pending != 0 && !s.Home {
		i := bits.Len16(s.Pending) - 1
		v.zone(10, 211, 128, 65, "found")
		v.Box(22, 222, 43, 40, 6, Ink)
		v.Box(24, 224, 39, 36, 5, 0xffcf5f)
		v.Item(44, 242, i, 2)
		v.Star(65, 222+t/14%2*2, 5, Cream)
		v.Outline(13, 263, Cream, Ink, Small, 1, game.Items[i].Name)
	}
	hint := "클릭 또는 스페이스바로 땅 파기"
	if s.Work > 0 {
		hint = "꾹 누르면 계속 파요"
	}
	if s.Helpers > 0 {
		hint = fmt.Sprintf("%s  ·  동료 %d명  ·  %.2f배", game.Tools[s.Tool], s.Helpers, s.Mult())
	}
	if s.Done() {
		hint = "청과점 도착!"
		v.Leek(231, 194, 2)
	}
	if l := s.Layer(); !s.Done() && float64(l.End)-s.Depth() <= 5 {
		name := "청과점"
		if s.Zone() < 4 {
			name = game.Layers[s.Zone()+1].Name
		}
		hint = "아래에 " + name + " 간판이 보여요!"
		v.Star(286, 260, 6, Gold)
	}
	center := 187
	if s.Work >= game.At(20) && !s.Done() {
		center = 162
		if s.Helpers > 0 {
			hint = fmt.Sprintf("%s  ·  %.2f배", game.Tools[s.Tool], s.Mult())
		}
		if s.Pending != 0 && Measure(Bold, hint) > 138 {
			hint = game.Tools[s.Tool] + " 장착"
		}
		v.burstButton()
	}
	w := Measure(Bold, hint) + 22
	v.Box(center-w/2, 256, w, 29, 4, Ink)
	v.Box(center+2-w/2, 258, w-4, 25, 3, 0x623735)
	v.Center(center, 265, Cream, Bold, hint)
	if !s.Done() {
		v.clickButton()
	}
	v.stats()
	v.depth()
	v.shop()
}
func (v *View) Render() {
	v.targets = v.targets[:0]
	if v.Mini && !v.ReadError {
		v.renderMini()
		return
	}
	if v.Menu == "hub" {
		v.drawHub()
	} else {
		v.field()
		v.extras()
	}
	v.nav()
	if v.Menu != "" && v.Menu != "hub" {
		v.targets = v.targets[:0]
		v.Shade()
		v.dialog()
	}
	if v.ReadError {
		v.targets = v.targets[:0]
		v.Shade()
		v.Panel(104, 124, 368, 112)
		v.Center(288, 145, Ink, Bold, "저장 파일을 읽을 수 없어요.")
		v.Center(288, 173, Brown, Normal, "진행 기록을 보호하기 위해 게임을 멈췄어요.")
		v.Center(288, 201, Brown, Small, "Digmoney 폴더의 save.json을 확인해 주세요.")
	} else if v.SaveError {
		v.btn(135, 3, 306, 27, "retry", "저장 실패! 여기를 눌러 다시 저장하세요", 2)
	}
}
