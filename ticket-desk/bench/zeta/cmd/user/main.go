package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/user/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
