package main

import (
	"context"
	"os"

	"github.com/spf13/cobra"

	"example.com/zeta/devtools/bootstrap"
	"example.com/zeta/devtools/reset"
	"example.com/zeta/devtools/seed"
	"example.com/zeta/devtools/smoke"
	"example.com/zeta/internal/runtime"
)

func main() {
	root := runtime.NewRoot("zeta", "Operator tooling for the local stack",
		runtime.Operator("setup", "Create the tables, streams, bucket, event bus, queues and rules the services expect", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			return bootstrap.Setup(ctx, env.Settings, os.Stdout)
		}),
		runtime.Operator("seed", "Load the sample data set into every service", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			return seed.Run(ctx, env.Settings, os.Stdout)
		}),
		runtime.Operator("reset", "Empty every table and the bucket, then load the sample data set", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			return reset.Run(ctx, env.Settings, os.Stdout)
		}),
		runtime.Operator("smoke", "Walk a ticket through its life across the running services", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			return smoke.Run(ctx, env.Settings, os.Stdout)
		}),
	)
	runtime.Execute(root)
}
