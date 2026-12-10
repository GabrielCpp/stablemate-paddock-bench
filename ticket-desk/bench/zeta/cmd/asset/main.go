package main

import (
	"example.com/zeta/asset/app"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
