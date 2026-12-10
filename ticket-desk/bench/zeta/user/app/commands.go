package app

import (
	"context"
	"fmt"
	"log/slog"

	"github.com/spf13/cobra"

	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
	dynamo "example.com/zeta/internal/store"
)

func NewRootCmd() *cobra.Command {
	return runtime.NewRoot("zeta-user", "User service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.Operator("seed", "Create the sample users and teams", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			users, teams, err := c.Seed(ctx)
			if err != nil {
				return err
			}
			fmt.Printf("seeded %d users and %d teams\n", users, teams)
			return nil
		}),
		runtime.Operator("get <sub>", "Print a user as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			user, found, err := c.Store.User(ctx, args[0])
			if err != nil {
				return err
			}
			if !found {
				return fmt.Errorf("user %s not found", args[0])
			}
			row, err := dynamo.Fields(user)
			if err != nil {
				return err
			}
			return runtime.PrintJSON(row)
		}),
		runtime.Operator("list", "Print every user as JSON", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			users, err := c.Store.AllUsers(ctx)
			if err != nil {
				return err
			}
			rows := make([]map[string]any, 0, len(users))
			for _, u := range users {
				row, err := dynamo.Fields(u)
				if err != nil {
					return err
				}
				rows = append(rows, row)
			}
			return runtime.PrintJSON(rows)
		}),
	)
}
