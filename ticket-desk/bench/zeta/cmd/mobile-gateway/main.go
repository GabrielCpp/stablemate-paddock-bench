package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/mobile-gateway/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
