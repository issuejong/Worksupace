//go:build !windows

package main

func acquire() (func(), error) { return func() {}, nil }
