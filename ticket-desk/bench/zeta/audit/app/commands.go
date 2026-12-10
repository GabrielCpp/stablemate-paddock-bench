package app

import (
	"context"
	"fmt"
	"log/slog"
	"time"

	"github.com/spf13/cobra"

	"example.com/zeta/audit/domain"
	"example.com/zeta/audit/service"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
	dynamo "example.com/zeta/internal/store"
)

func rows(events []domain.Event) ([]map[string]any, error) {
	out := make([]map[string]any, 0, len(events))
	for _, e := range events {
		row, err := dynamo.Fields(e)
		if err != nil {
			return nil, err
		}
		out = append(out, row)
	}
	return out, nil
}

func line(e domain.Event) string {
	return fmt.Sprintf("%s %s %s %s/%s before=%s after=%s", e.At.UTC().Format(time.RFC3339), e.Actor, e.Action, e.ObjectKind, e.ObjectID, e.BeforeJSON, e.AfterJSON)
}

func NewRootCmd() *cobra.Command {
	list := runtime.Operator("list", "Print audit events as JSON", cobra.NoArgs, nil)
	object := list.Flags().String("object", "", "the object id, such as TD-12")
	kind := list.Flags().String("kind", "", "the object kind, ticket by default when --object is given")
	actor := list.Flags().String("actor", "", "only events by this actor")
	action := list.Flags().String("action", "", "only events of this action")
	list.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		filter := service.Filter{ObjectID: *object, ObjectKind: *kind, Actor: *actor, Action: *action}
		if *object != "" && *kind == "" {
			filter.ObjectKind = domain.KindTicket
		}
		events, err := c.Service.Find(cmd.Context(), filter)
		if err != nil {
			return err
		}
		out, err := rows(events)
		if err != nil {
			return err
		}
		return runtime.PrintJSON(out)
	}
	tail := runtime.Operator("tail", "Print audit events as they are written", cobra.NoArgs, nil)
	once := tail.Flags().Bool("once", false, "print today's events and exit")
	tail.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		seen := map[string]bool{}
		for {
			now := time.Now().UTC()
			events, err := c.Store.ByDay(cmd.Context(), now, time.Time{}, time.Time{})
			if err != nil {
				return err
			}
			for _, e := range events {
				if !seen[e.SK] {
					seen[e.SK] = true
					fmt.Println(line(e))
				}
			}
			if *once {
				return nil
			}
			select {
			case <-cmd.Context().Done():
				return nil
			case <-time.After(2 * time.Second):
			}
		}
	}
	return runtime.NewRoot("zeta-audit", "Audit service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"ingest"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			ingest, err := c.IngestRunner()
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"ingest": ingest}, nil
		}),
		runtime.Operator("seed", "Nothing to seed, the log fills from the bus", cobra.NoArgs, func(context.Context, runtime.Env, []string) error {
			fmt.Println("seeded 0 audit events")
			return nil
		}),
		runtime.Operator("get <event-id>", "Print one audit event as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			events, err := c.Store.All(ctx)
			if err != nil {
				return err
			}
			for _, e := range events {
				if e.ID == args[0] {
					row, err := dynamo.Fields(e)
					if err != nil {
						return err
					}
					return runtime.PrintJSON(row)
				}
			}
			return fmt.Errorf("audit event %s not found", args[0])
		}),
		list,
		tail,
	)
}
