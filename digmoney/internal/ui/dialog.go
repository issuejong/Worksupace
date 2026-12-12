package ui

import (
	"fmt"
	. "github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/issuejong/Worksupace/digmoney/internal/game"
)

func (v *View) header(title string) {
	v.Frame(101, 23, 374, 311, 0xae613d, 0xeea856, 0x713830)
	v.Panel(108, 61, 360, 265)
	v.Center(288, 38, Ink, Bold, title)
	v.Center(288, 37, Cream, Bold, title)
	v.btn(436, 29, 29, 26, "close", "X", 0)
}
func (v *View) row(y int, label, value string) {
	v.Print(135, y, Brown, Normal, 1, label)
	v.Right(441, y, Ink, Bold, value)
}
func (v *View) collection() {
	s := v.S
	bag := v.Menu == "bag"
	title := fmt.Sprintf("분실물 도감   ·   반환 %d / 10", game.Count(s.Returned))
	if bag {
		title = fmt.Sprintf("보관함   ·   미처리 %d개", game.Count(s.Pending))
	}
	v.header(title)
	n := 0
	for pass := range 2 {
		for i, item := range game.Items {
			mask := uint16(1 << i)
			waiting := s.Pending&mask != 0
			if (pass == 0) != waiting || bag && (s.Pending|s.Given|s.Sold|s.Rewarded)&mask == 0 {
				continue
			}
			x := 118 + (n%2)*171
			y := 75 + (n/2)*40
			n++
			if s.Seen&mask == 0 {
				v.Box(x, y, 168, 36, 3, 0xf1dbaf)
				v.Print(x+12, y+12, Brown, Small, 1, fmt.Sprintf("%dm   ·   미발견", item.Depth))
				continue
			}
			act := "item" + fmt.Sprint(i)
			c := 0xffdd96
			if v.zone(x, y, 168, 36, act) {
				c = 0xffcf5d
			}
			v.Box(x, y, 168, 36, 3, c)
			v.Item(x+16, y+18, i, 1)
			status := "발견"
			if s.Returned&mask != 0 {
				status = "반환 완료"
			}
			if s.Rewarded&mask != 0 {
				status = "답례금 수령"
			}
			if s.Sold&mask != 0 {
				status = "판매 완료"
			}
			if waiting {
				status = "보관 중"
				if s.Home {
					status = "다음 회차에 재발견"
				}
			}
			v.Print(x+31, y+5, Ink, Bold, 1, item.Name)
			v.Print(x+31, y+21, Teal, Small, 1, fmt.Sprintf("%dm · %s", item.Depth, status))
		}
	}
	if n == 0 {
		v.Item(288, 141, 0, 3)
		v.Center(288, 194, Brown, Bold, "아직 주운 물건이 없어요.")
		v.Center(288, 219, Teal, Normal, "5m 아래에 빨간 장갑이 보여요.")
	}
	if s.Done() && !s.Home {
		v.btn(148, 282, 280, 30, "market", "청과점으로", 1)
	} else if bag {
		v.btn(148, 282, 280, 30, "book", "분실물 도감 보기", 0)
	} else {
		v.btn(148, 282, 280, 30, "bag", "이번 회차 보관함", 0)
	}
}
func (v *View) dialog() {
	s := v.S
	switch v.Menu {
	case "bag", "book":
		v.collection()
	case "item":
		i := v.Index
		item := game.Items[i]
		mask := uint16(1 << i)
		v.header(fmt.Sprintf("%dm   ·   %s", item.Depth, item.Name))
		v.Item(288, 112, i, 3)
		v.Center(288, 157, Brown, Bold, "주인   "+item.Owner)
		if s.Pending&mask != 0 && !s.Home {
			v.Center(288, 184, Teal, Normal, "돌려주면 다음 회차에도 채굴 속도가 빨라져요.")
			v.btn(127, 211, 322, 31, "give", fmt.Sprintf("돌려주기   영구 +5%%    %.2f배 → %.2f배", s.Mult(), s.Mult()+.05), 1)
			v.btn(127, 248, 322, 30, "sell", won(item.Value)+"에 팔기", 2)
			v.btn(127, 285, 322, 27, "close", "나중에 결정하기", 0)
		} else {
			if s.Returned&mask != 0 {
				v.Center(288, 189, Ink, Normal, "“"+item.Reply+"”")
				msg := "다음 회차부터 답례금 " + won(item.Value)
				if s.Rewarded&mask != 0 {
					msg = "이번 회차 답례금 +" + won(item.Value)
				}
				v.Center(288, 227, Teal, Bold, msg)
			} else {
				if s.Sold&mask != 0 {
					v.Center(288, 190, Ink, Bold, won(item.Value)+"에 팔았어요.")
				}
				v.Center(288, 226, Brown, Normal, "다음 회차에 다시 찾아 돌려줄 수 있어요.")
			}
			v.btn(157, 270, 262, 33, "close", "확인", 0)
		}
	case "settings":
		v.header("설정")
		for i, off := range []bool{s.Silent, s.Still, s.NoVibration} {
			label := []string{"효과음", "화면 흔들림", "게임패드 진동"}[i]
			v.Print(139, 92+i*44, Ink, Bold, 1, label)
			name, kind := "켜짐", 1
			if off {
				name = "꺼짐"
				kind = 0
			}
			v.btn(334, 81+i*44, 100, 32, []string{"sound", "shake", "vibrate"}[i], name, kind)
		}
		v.Center(288, 218, Brown, Small, "클릭 · Space · 패드 A  /  길게 누르면 0.5초마다 채굴")
		v.Center(288, 238, Brown, Small, "자리를 비우면 동료가 25% 속도로 최대 2시간 일해요.")
		v.Center(288, 261, Teal, Small, v.Build+"  ·  "+v.Update)
		v.btn(141, 281, 294, 30, "stats", "수입과 기록 보기", 0)
	case "stats":
		v.header("수입과 기록")
		v.row(81, "보유 금액", won(s.Money()))
		v.row(105, "한 삽 / 초당 기본 수입", won(game.Power[s.Tool]*s.Layer().Rate)+" / "+won(game.Auto[s.Helpers]*s.Layer().Rate))
		v.row(129, "반환 보너스", fmt.Sprintf("+%d%%", game.Count(s.Returned)*5))
		v.row(153, "환생 보너스", fmt.Sprintf("+%d%%", min(3, s.Rebirths)*50))
		v.row(177, "채굴 배율", fmt.Sprintf("%.2f배", s.Mult()))
		v.row(201, "최고 깊이", fmt.Sprintf("%.1fm", game.Depth(s.Highest)))
		best := "아직 없음"
		if s.BestMS > 0 {
			best = duration(s.BestMS)
		}
		v.row(225, "최단 기록 (오프라인 제외)", best)
		v.row(249, fmt.Sprintf("%d회차", s.Rebirths+1), duration(s.TimeMS))
		v.btn(140, 278, 296, 33, "crew", "동료 명단", 1)
	case "crew":
		v.header(fmt.Sprintf("동료 %d명   ·   초당 작업량 %.2f", s.Helpers, float64(game.Auto[s.Helpers])*s.Mult()))
		for i := 1; i <= 9; i++ {
			y := 83 + 25*(i-1)
			v.Friend(146, y, i, 1, v.Tick)
			v.Print(174, y-5, Ink, Normal, 1, game.Crew[i])
			status := "미고용"
			if s.Helpers >= i {
				status = fmt.Sprintf("+%.2f /초", float64(game.Auto[i]-game.Auto[i-1])*s.Mult())
			}
			v.Right(437, y-5, Teal, Normal, status)
		}
	case "offline":
		v.header("다녀왔어요?")
		v.Friend(288, 113, max(1, s.Helpers), 3, v.Tick)
		v.Center(288, 159, Teal, Bold, fmt.Sprintf("동료가 %.2fm를 팠어요!", v.Offline.Distance))
		v.row(190, "채굴 수입", "+"+won(v.Offline.Earned))
		v.row(214, "답례금", "+"+won(v.Offline.Tips))
		v.row(238, "새 분실물", fmt.Sprintf("%d개", v.Offline.Found))
		v.btn(139, 271, 298, 34, "close", "확인", 1)
	case "market":
		v.header("지하 1,000m 청과점")
		v.Leek(158, 111, 2)
		v.Print(205, 85, Brown, Bold, 1, "“대파 한 단에 2천만 원.”")
		v.Print(205, 109, Ink, Normal, 1, "“왜 이렇게 비싸요?”")
		v.Print(205, 133, Brown, Bold, 1, "“여기까지 배달해 보셨어요?”")
		v.row(164, "보유 금액", won(s.Money()))
		v.row(185, "대파 한 단", "-"+won(game.Leek))
		v.row(206, "사고 남는 돈", won(s.Money()-game.Leek))
		if s.Pending != 0 {
			v.btn(132, 228, 312, 31, "bag", fmt.Sprintf("미처리 %d개   ·   먼저 확인하기", game.Count(s.Pending)), 0)
		}
		v.btn(132, 270, 312, 37, "leek", "대파 사서 귀가하기", 1)
	case "home":
		v.header("심부름 완료!")
		v.Center(288, 79, Ink, Bold, "엄마   “아까 옆집에서 한 단 줬는데.”")
		if s.Golden {
			for i := 1; i <= 9; i++ {
				x := 136 + i*30
				v.Friend(x, 116, i, 1, v.Tick)
				if i%2 == 0 {
					v.Oval(x, 129, 11, 3, Brown)
					v.Oval(x, 127, 9, 2, 0x6dba55)
				}
			}
			v.Center(288, 143, Teal, Small, "다 같이 대파 잔치! 황금 숟가락을 얻었어요.")
			v.Tool(432, 115, 10, 2)
		} else {
			v.Leek(288, 125, 2)
		}
		tag := "완주 시간"
		if s.UsedAway {
			tag += " (오프라인 포함)"
		}
		v.row(169, tag, duration(s.TimeMS))
		v.row(189, "채굴액", won(s.Mined/game.Unit))
		v.row(209, "판매액 / 답례금", won(s.Sales)+" / "+won(s.Tips))
		v.row(229, "이번에 돌려준 물건", fmt.Sprintf("%d개", game.Count(s.Given)))
		v.row(249, "남은 돈", won(s.Money()))
		v.btn(131, 275, 111, 34, "book", "도감", 0)
		v.btn(250, 275, 195, 34, "confirm", "다시 파기", 1)
	case "confirm":
		v.header("다시 파기")
		next := *s
		next.Restart()
		v.Center(288, 102, Teal, Bold, fmt.Sprintf("영구 채굴 배율   %.2f배 → %.2f배", s.Mult(), next.Mult()))
		v.Center(288, 142, Ink, Normal, "돈, 깊이, 장비, 동료, 보관함을 초기화해요.")
		v.Center(288, 168, Ink, Normal, "도감과 답장, 보너스, 외형, 기록, 설정은 남아요.")
		v.Center(288, 211, Brown, Small, "처음 세 번까지 환생할 때마다 0.5배씩 더해요.")
		v.btn(131, 264, 145, 40, "close", "취소", 0)
		v.btn(285, 264, 160, 40, "restart", "환생 확정", 1)
	}
}
