package main

import (
	"example.com/zeta/internal/runtime"
	"example.com/zeta/reporting/app"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
