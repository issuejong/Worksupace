package main

import (
	"fmt"
	"github.com/hajimehoshi/ebiten/v2"
	"github.com/hajimehoshi/ebiten/v2/audio"
	"github.com/hajimehoshi/ebiten/v2/inpututil"
	"github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/ui"
	"github.com/issuejong/Worksupace/digmoney/internal/update"
	"image"
	"log"
	"os"
	"path/filepath"
	"runtime"
	"strconv"
	"time"
)

var build = "0"

type app struct {
	mini                                   bool
	restoreX, restoreY, restoreW, restoreH int
	music                                  *musicPlayer
	c                                      *ui.Controller
	paused                                 bool
	updates                                chan string
	pads                                   []ebiten.GamepadID
}

func (a *app) Layout(w, h int) (int, int) {
	if a.mini {
		return ui.MiniW, ui.MiniH
	}
	return art.Width, ui.ScreenHeight
}
func (a *app) Draw(screen *ebiten.Image) {
	if screen.Bounds().Dx() == ui.MiniW {
		if pix := a.c.MiniPixels(); len(pix) > 0 {
			screen.WritePixels(pix)
		}
		return
	}
	screen.WritePixels(a.c.Pix)
}
func (a *app) syncWindow() {
	if a.mini == a.c.Mini {
		return
	}
	a.mini = a.c.Mini
	if a.mini {
		a.restoreX, a.restoreY = ebiten.WindowPosition()
		a.restoreW, a.restoreH = ebiten.WindowSize()
		ebiten.SetWindowSizeLimits(ui.MiniW, ui.MiniH, -1, -1)
		ebiten.SetWindowSize(ui.MiniW, ui.MiniH)
		w, h := ebiten.Monitor().Size()
		ebiten.SetWindowPosition(max(0, w-ui.MiniW-30), max(30, h-ui.MiniH-100))
	} else {
		ebiten.SetWindowSizeLimits(art.Width, ui.ScreenHeight, -1, -1)
		ebiten.SetWindowSize(a.restoreW, a.restoreH)
		ebiten.SetWindowPosition(a.restoreX, a.restoreY)
	}
	ebiten.SetWindowFloating(a.mini)
}
func (a *app) Update() error {
	now := time.Now().UnixMilli()
	c := a.c
	if ebiten.IsWindowBeingClosed() {
		if !a.paused && !c.ReadError {
			c.Step(now)
			c.Save(now)
		}
		return ebiten.Termination
	}
	select {
	case msg := <-a.updates:
		c.Update = msg
		if msg == update.Ready {
			c.Notify(msg)
		}
	default:
	}
	a.music.sync(c.S, ebiten.IsFocused() && !c.ReadError)
	if !ebiten.IsFocused() && a.mini {
		c.Cancel()
		c.Step(now)
		c.Render()
		return nil
	}
	if !ebiten.IsFocused() {
		if !a.paused {
			c.Step(now)
			c.Cancel()
			c.Save(now)
			a.paused = true
		}
		return nil
	}
	if a.paused {
		c.Resume(now)
		a.paused = false
		c.Render()
		return nil
	}
	old := c.Menu
	c.Step(now)
	c.X, c.Y = ebiten.CursorPosition()
	action := c.HitTest(c.X, c.Y)
	if old != c.Menu {
		c.Render()
		return nil
	}
	a.pads = ebiten.AppendGamepadIDs(a.pads[:0])
	bossKey := -1
	if c.BossPlaying() {
		bossKey = bossInput(c)
	}
	if inpututil.IsKeyJustPressed(ebiten.KeyEscape) {
		if c.Mini {
			c.Act("mini", now)
		} else if c.Menu == "" {
			c.Act("settings", now)
		} else {
			c.Act("close", now)
		}
	} else if c.BrowsingBoss() && inpututil.IsKeyJustPressed(ebiten.KeyArrowLeft) {
		c.Act("do:prev", now)
	} else if c.BrowsingBoss() && inpututil.IsKeyJustPressed(ebiten.KeyArrowRight) {
		c.Act("do:next", now)
	} else if bossKey >= 0 {
		c.PlayBoss(bossKey, now)
	} else if action != "dig" && inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonLeft) {
		c.Act(action, now)
	} else {
		mouse := ebiten.IsMouseButtonPressed(ebiten.MouseButtonLeft)
		var hit bool
		if mouse {
			if action == "dig" {
				hit = c.Input("mouse", inpututil.IsMouseButtonJustPressed(ebiten.MouseButtonLeft), true, now)
			} else {
				c.Cancel()
			}
		} else if ebiten.IsKeyPressed(ebiten.KeySpace) {
			hit = c.Input("space", inpututil.IsKeyJustPressed(ebiten.KeySpace), true, now)
		} else if len(a.pads) > 0 {
			const key = ebiten.StandardGamepadButtonRightBottom
			hit = c.Input("pad", inpututil.IsStandardGamepadButtonJustPressed(a.pads[0], key), ebiten.IsStandardGamepadButtonPressed(a.pads[0], key), now)
		} else {
			c.Cancel()
		}
		if hit && !c.S.NoVibration && len(a.pads) > 0 {
			ebiten.VibrateGamepad(a.pads[0], &ebiten.VibrateGamepadOptions{Duration: 45 * time.Millisecond, WeakMagnitude: .32, StrongMagnitude: .09})
		}
	}
	c.Render()
	a.syncWindow()
	if action != "" && action != "locked" {
		ebiten.SetCursorShape(ebiten.CursorShapePointer)
	} else {
		ebiten.SetCursorShape(ebiten.CursorShapeDefault)
	}
	return nil
}
func bossInput(c *ui.Controller) int {
	for i := range 8 {
		if inpututil.IsKeyJustPressed(ebiten.KeyDigit1+ebiten.Key(i)) || inpututil.IsKeyJustPressed(ebiten.KeyNumpad1+ebiten.Key(i)) {
			return i
		}
	}
	if inpututil.IsKeyJustPressed(ebiten.KeyArrowLeft) {
		return c.Direction(false)
	}
	if inpututil.IsKeyJustPressed(ebiten.KeyArrowRight) {
		return c.Direction(true)
	}
	if inpututil.IsKeyJustPressed(ebiten.KeySpace) {
		return c.PrimaryBossKey()
	}
	return -1
}
func main() {
	release, err := acquire()
	if err != nil {
		return
	}
	defer release()
	folder, err := os.UserConfigDir()
	if err != nil {
		log.Fatal(err)
	}
	if dir := os.Getenv("LOCALAPPDATA"); runtime.GOOS == "windows" && dir != "" {
		folder = dir
	}
	c := ui.Open(filepath.Join(folder, "Digmoney", "save.json"), time.Now().UnixMilli())
	ctx := audio.NewContext(hz)
	c.Sound = effects(ctx)
	a := &app{c: c, music: music(ctx), updates: make(chan string, 1)}
	c.Build = "빌드 " + build
	c.Update = "로컬 개발판"
	ver, err := strconv.Atoi(build)
	if err == nil && ver >= 0 && runtime.GOOS == "windows" {
		u := &update.Updater{}
		defer u.Close()
		c.Update = "업데이트 확인 중"
		go func() {
			update.CleanPrevious()
			for {
				status := u.Run(ver)
				a.updates <- status
				if status == update.Ready {
					return
				}
				time.Sleep(15 * time.Minute)
			}
		}()
	}
	ebiten.SetWindowTitle("땅 파서 돈 벌기")
	ebiten.SetWindowIcon([]image.Image{art.Icon()})
	width, height := ebiten.Monitor().Size()
	scale := min(2., float64(width-48)/art.Width, float64(height-110)/ui.ScreenHeight)
	scale = max(1., scale)
	ebiten.SetWindowSize(int(art.Width*scale), int(ui.ScreenHeight*scale))
	ebiten.SetWindowResizingMode(ebiten.WindowResizingModeEnabled)
	ebiten.SetWindowSizeLimits(art.Width, ui.ScreenHeight, -1, -1)
	ebiten.SetWindowClosingHandled(true)
	ebiten.SetRunnableOnUnfocused(true)
	ebiten.SetTPS(60)
	if err := ebiten.RunGame(a); err != nil {
		log.Fatal(fmt.Errorf("game: %w", err))
	}
}
