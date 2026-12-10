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

func timersCommand(use, short string) *cobra.Command {
	return runtime.Operator(use+" <ticket>", short, cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
		c, err := NewContainer(ctx, env.Settings, env.Logger)
		if err != nil {
			return err
		}
		timers, err := c.Store.Timers(ctx, args[0])
		if err != nil {
			return err
		}
		rows := make([]map[string]any, 0, len(timers))
		for _, t := range timers {
			row, err := dynamo.Fields(t)
			if err != nil {
				return err
			}
			row["remaining_minutes"] = t.Remaining(c.Calendar, c.Service.Now())
			rows = append(rows, row)
		}
		return runtime.PrintJSON(rows)
	})
}

func NewRootCmd() *cobra.Command {
	return runtime.NewRoot("zeta-sla", "SLA service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"clock", "escalate"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			clk, err := c.ClockRunner()
			if err != nil {
				return nil, err
			}
			esc, err := c.EscalateRunner()
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"clock": clk, "escalate": esc}, nil
		}),
		runtime.Operator("seed", "Create the SLA policies and the timers of the sample tickets", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			if err := env.Settings.Require("SERVICE_TOKEN"); err != nil {
				return err
			}
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			created, err := c.Seed(ctx)
			if err != nil {
				return err
			}
			fmt.Printf("seeded timers for %d tickets\n", created)
			return nil
		}),
		timersCommand("get", "Print the timers of a ticket as JSON"),
		timersCommand("timers", "Print the timers of a ticket as JSON"),
		runtime.Operator("list", "Print the SLA policies as JSON", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			policies, err := c.Store.Policies(ctx)
			if err != nil {
				return err
			}
			rows := make([]map[string]any, 0, len(policies))
			for _, p := range policies {
				row, err := dynamo.Fields(p)
				if err != nil {
					return err
				}
				rows = append(rows, row)
			}
			return runtime.PrintJSON(rows)
		}),
	)
}
