package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/knowledge/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
