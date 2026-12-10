package main

import (
	"example.com/zeta/devtools/pushstub"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(runtime.NewRoot("zeta-push-stub", "Local stand-in for the push provider",
		runtime.ServeCommand(pushstub.Build),
	))
}
