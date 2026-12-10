package main

import (
	"example.com/zeta/dynamostream/app"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(app.NewRootCmd())
}
