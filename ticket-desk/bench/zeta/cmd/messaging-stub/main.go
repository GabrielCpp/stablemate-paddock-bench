package main

import (
	"example.com/zeta/devtools/messagingstub"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(runtime.NewRoot("zeta-messaging-stub", "Local stand-in for the messaging provider",
		runtime.ServeCommand(messagingstub.Build),
	))
}
