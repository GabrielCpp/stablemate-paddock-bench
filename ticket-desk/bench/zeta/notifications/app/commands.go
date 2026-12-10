package app

import (
	"context"
	"fmt"
	"log/slog"
	"os"

	"github.com/spf13/cobra"

	"example.com/zeta/internal/config"
	"example.com/zeta/internal/queue"
	"example.com/zeta/internal/runtime"
	dynamo "example.com/zeta/internal/store"
)

func NewRootCmd() *cobra.Command {
	tail := runtime.Operator("tail", "Print events as they land on the notifications tap queue", cobra.NoArgs, nil)
	once := tail.Flags().Bool("once", false, "print what is queued and exit")
	tail.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		if err := env.Settings.Require("QUEUE_URL_NOTIFICATIONS_TAP"); err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		return queue.Tail(cmd.Context(), c.SQS, env.Settings.QueueURL("notifications-tap"), os.Stdout, !*once)
	}
	list := runtime.Operator("list", "Print one user's notifications as JSON", cobra.NoArgs, nil)
	user := list.Flags().String("user", "", "the recipient's login")
	list.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		rows, err := c.Store.Notifications(cmd.Context(), *user)
		if err != nil {
			return err
		}
		out := make([]map[string]any, 0, len(rows))
		for _, n := range rows {
			row, err := dynamo.Fields(n)
			if err != nil {
				return err
			}
			out = append(out, row)
		}
		return runtime.PrintJSON(out)
	}
	if err := list.MarkFlagRequired("user"); err != nil {
		panic(err)
	}
	return runtime.NewRoot("zeta-notifications", "Notifications service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"dispatch"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			dispatch, err := c.DispatchRunner()
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"dispatch": dispatch}, nil
		}),
		runtime.Operator("seed", "Register the sample phone for the first customer", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			if err := c.Seed(ctx); err != nil {
				return err
			}
			fmt.Println("seeded 1 device")
			return nil
		}),
		runtime.Operator("get <id>", "Print a notification as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			n, err := c.Store.Find(ctx, args[0])
			if err != nil {
				return err
			}
			row, err := dynamo.Fields(n)
			if err != nil {
				return err
			}
			return runtime.PrintJSON(row)
		}),
		list,
		tail,
	)
}
