package main

import "golang.org/x/sys/windows"

func acquire() (func(), error) {
	name, err := windows.UTF16PtrFromString("Local\\Issuejong.Digmoney.Game")
	if err != nil {
		return nil, err
	}
	h, err := windows.CreateMutex(nil, false, name)
	if err != nil {
		if h != 0 {
			windows.CloseHandle(h)
		}
		return nil, err
	}
	return func() { windows.CloseHandle(h) }, nil
}
