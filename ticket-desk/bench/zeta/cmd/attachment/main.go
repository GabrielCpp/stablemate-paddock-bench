package main

import (
	"example.com/zeta/attachment/app"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
