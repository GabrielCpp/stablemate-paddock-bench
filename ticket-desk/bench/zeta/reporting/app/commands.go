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
	list := runtime.Operator("list", "Print the scheduled reports as JSON", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
		c, err := NewContainer(ctx, env.Settings, env.Logger)
		if err != nil {
			return err
		}
		schedules, err := c.Store.Schedules(ctx)
		if err != nil {
			return err
		}
		out := []map[string]any{}
		for _, sc := range schedules {
			row, err := dynamo.Fields(sc)
			if err != nil {
				return err
			}
			out = append(out, row)
		}
		return runtime.PrintJSON(out)
	})
	return runtime.NewRoot("zeta-reporting", "Reporting service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"scheduler"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"scheduler": c.SchedulerRunner()}, nil
		}),
		runtime.Operator("seed", "Nothing to seed, schedules are created by admins", cobra.NoArgs, func(context.Context, runtime.Env, []string) error {
			fmt.Println("seeded 0 reports")
			return nil
		}),
		runtime.Operator("get <id>", "Print a scheduled report and its latest results as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			sc, err := c.Store.Schedule(ctx, args[0])
			if err != nil {
				return err
			}
			row, err := dynamo.Fields(sc)
			if err != nil {
				return err
			}
			results, err := c.Store.Results(ctx, args[0])
			if err != nil {
				return err
			}
			out := make([]map[string]any, 0, len(results))
			for _, r := range results {
				item, err := dynamo.Fields(r)
				if err != nil {
					return err
				}
				out = append(out, item)
			}
			return runtime.PrintJSON(map[string]any{"schedule": row, "results": out})
		}),
		list,
	)
}
