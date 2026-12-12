package main

import (
	"github.com/issuejong/Worksupace/digmoney/internal/art"
	"github.com/tc-hib/winres"
	"os"
)

func must(err error) {
	if err != nil {
		panic(err)
	}
}
func main() {
	var res winres.ResourceSet
	icon, err := winres.NewIconFromResizedImage(art.Icon(), []int{16, 24, 32, 48, 64, 128, 256})
	must(err)
	must(res.SetIcon(winres.ID(1), icon))
	f, err := os.Create("game_windows_amd64.syso")
	must(err)
	must(res.WriteObject(f, winres.ArchAMD64))
	must(f.Close())
}
