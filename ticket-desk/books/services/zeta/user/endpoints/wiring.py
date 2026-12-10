"""Where every call of the user service enters: the gRPC adapter, the process that serves it and the
shared server that checks the credential before any handler runs."""

SERVER = "user/server/server.go::"
WIRING = (
    SERVER + "New",
    SERVER + "Server.Register",
    "user/app/container.go::NewContainer",
    "user/app/container.go::Container.ServeRunner",
    "user/app/commands.go::NewRootCmd",
)
