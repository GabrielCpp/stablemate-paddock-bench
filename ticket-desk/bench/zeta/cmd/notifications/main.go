package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/notifications/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
