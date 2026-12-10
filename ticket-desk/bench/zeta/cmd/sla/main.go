package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/sla/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
