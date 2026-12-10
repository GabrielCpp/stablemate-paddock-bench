package main

import (
	"example.com/zeta/devtools/oidcmock"
	"example.com/zeta/internal/runtime"
)

func main() {
	runtime.Execute(runtime.NewRoot("zeta-oidc-mock", "Local OpenID Connect issuer with fixed users",
		runtime.ServeCommand(oidcmock.Build),
	))
}
