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
	list := runtime.Operator("list", "Print tickets as JSON", cobra.NoArgs, nil)
	status := list.Flags().String("status", "", "only tickets in this status")
	customer := list.Flags().String("customer", "", "only this customer's tickets")
	list.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		tickets, err := c.Store.All(cmd.Context())
		if err != nil {
			return err
		}
		var out []map[string]any
		for _, t := range tickets {
			if (*status == "" || string(t.Status) == *status) && (*customer == "" || t.CustomerID == *customer) {
				row, err := dynamo.Fields(t)
				if err != nil {
					return err
				}
				out = append(out, row)
			}
		}
		return runtime.PrintJSON(out)
	}
	return runtime.NewRoot("zeta-ticket", "Ticket service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"autoclose"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"autoclose": c.AutoClose().Run}, nil
		}),
		runtime.Operator("seed", "Create the sample tickets", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			created, err := c.Seed(ctx)
			if err != nil {
				return err
			}
			fmt.Printf("seeded %d tickets\n", created)
			return nil
		}),
		runtime.Operator("get <id>", "Print a ticket, its comments and its history as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			ticket, err := c.Store.Get(ctx, args[0])
			if err != nil {
				return err
			}
			comments, err := c.Store.Comments(ctx, args[0])
			if err != nil {
				return err
			}
			history, err := c.Store.History(ctx, args[0])
			if err != nil {
				return err
			}
			return runtime.PrintJSON(map[string]any{"ticket": rows(ticket)[0], "comments": rows(comments...), "history": rows(history...)})
		}),
		list,
	)
}

func rows[T any](items ...T) []map[string]any {
	out := make([]map[string]any, 0, len(items))
	for _, item := range items {
		row, err := dynamo.Fields(item)
		if err != nil {
			continue
		}
		out = append(out, row)
	}
	return out
}
