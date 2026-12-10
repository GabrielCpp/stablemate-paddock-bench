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
	list := runtime.Operator("list", "Print articles as JSON", cobra.NoArgs, nil)
	status := list.Flags().String("status", "", "only articles in this status")
	category := list.Flags().String("category", "", "only articles in this category")
	list.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		articles, err := c.Store.All(cmd.Context())
		if err != nil {
			return err
		}
		out := []map[string]any{}
		for _, a := range articles {
			if (*status == "" || string(a.Status) == *status) && (*category == "" || a.Category == *category) {
				row, err := dynamo.Fields(a)
				if err != nil {
					return err
				}
				out = append(out, row)
			}
		}
		return runtime.PrintJSON(out)
	}
	return runtime.NewRoot("zeta-knowledge", "Knowledge service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"links"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			links, err := c.LinksRunner()
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"links": links}, nil
		}),
		runtime.Operator("seed", "Create the sample articles", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			created, err := c.Seed(ctx)
			if err != nil {
				return err
			}
			fmt.Printf("seeded %d articles\n", created)
			return nil
		}),
		runtime.Operator("get <id>", "Print an article, its ratings and its linked tickets as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			article, err := c.Store.Get(ctx, args[0])
			if err != nil {
				return err
			}
			row, err := dynamo.Fields(article)
			if err != nil {
				return err
			}
			links, err := c.Store.Tickets(ctx, args[0])
			if err != nil {
				return err
			}
			tickets := make([]string, 0, len(links))
			for _, l := range links {
				tickets = append(tickets, l.TicketID)
			}
			ratings, err := c.Store.Ratings(ctx, args[0])
			if err != nil {
				return err
			}
			return runtime.PrintJSON(map[string]any{"article": row, "tickets": tickets, "ratings": len(ratings)})
		}),
		list,
	)
}
