package main

import (
	"example.com/zeta/audit/app"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
