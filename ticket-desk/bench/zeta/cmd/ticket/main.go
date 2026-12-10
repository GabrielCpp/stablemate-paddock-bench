package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/ticket/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
