package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

const MiniW = 320
const MiniH = 96

func (v *View) multiLabel(plant bool) string {
	copy := *v.S
	before := copy.Cash()
	n := copy.BuyMany(plant, game.BatchSize[copy.L.Batch])
	return fmt.Sprintf("×%d   %s", n, v.money(before-copy.Cash()))
}
func (v *View) extras() {
	s := v.S
	l := &s.L
	if l.Pet > 0 {
		v.Pet(118, 203, l.Pet-1, l.PetPower(l.Pet-1), v.Tick)
	}
	if l.Title > 0 {
		v.Outline(179-Measure(Small, game.Titles[l.Title])/2, 137, Gold, Ink, Small, 1, game.Titles[l.Title])
	}
	if l.Combo >= 3 && s.Work >= game.At(20) {
		msg := num(l.Combo) + " 콤보"
		if l.Crit > 1 {
			msg += "   ×" + num(l.Crit) + "!"
		}
		v.Box(14, 120, Measure(Bold, msg)+16, 23, 4, Ink)
		v.Print(22, 126, Gold, Bold, 1, msg)
	}
	if l.Equipped != 0 {
		v.Tool(344, 223, []int{10, 3, 4, 6, 0, 8}[l.Equipped-1], 1)
	}
}
func (v *View) MiniPixels() []byte { return v.miniCanvas.Pix }
func (v *View) renderMini() {
	if v.miniCanvas.RGBA == nil {
		v.miniCanvas = New(MiniW, MiniH)
	}
	old := v.Canvas
	v.Canvas = v.miniCanvas
	s := v.S
	l := &s.L
	v.Frame(0, 0, MiniW, MiniH, 0x3d3048, 0x795775, Ink)
	v.Box(6, 6, 88, 83, 4, 0x2a6769)
	v.Rect(8, 75, 84, 11, 0x8b5336)
	v.Rect(8, 74, 84, 4, 0x8ed170)
	v.Dressed(41, 76, s.Tool, s.Golden, v.Tick, v.hitAge(), l.Outfit)
	if l.Pet > 0 {
		v.Pet(80, 63, l.Pet-1, 1, v.Tick)
	}
	v.zone(0, 0, MiniW, MiniH, "dig")
	v.Coin(111, 19, 1)
	v.Print(127, 14, Gold, Bold, 1, v.money(s.Cash()))
	_, a := s.RatesNow()
	v.Print(103, 38, 0x92ebba, Bold, 1, "초당 "+v.money(a*float64(s.Burst())))
	label := fmt.Sprintf("%s   %.1fm", s.Layer().Name, s.Depth())
	if s.Mine.Active {
		label = fmt.Sprintf("%s  ·  납품 %d/5", s.Mine.Site().Name, s.Mine.OrdersDone())
	}
	if v.SaveError {
		label = "저장 실패 · 전체 창 확인"
	}
	v.Print(103, 68, Cream, Small, 1, label)
	v.btn(248, 9, 65, 31, "mini", "복귀", 1)
	v.btn(248, 51, 65, 33, "boost", "황금맥", 2)
	v.Canvas = old
}
