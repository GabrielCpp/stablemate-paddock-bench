package app

import (
	"context"
	"fmt"
	"log/slog"
	"os"
	"text/tabwriter"
	"time"

	"github.com/spf13/cobra"

	"example.com/zeta/asset/domain"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
	dynamo "example.com/zeta/internal/store"
)

func NewRootCmd() *cobra.Command {
	list := runtime.Operator("list", "Print assets as JSON", cobra.NoArgs, nil)
	status := list.Flags().String("status", "", "only assets in this status")
	holder := list.Flags().String("holder", "", "only assets held by this user")
	list.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		assets, err := c.Store.All(cmd.Context())
		if err != nil {
			return err
		}
		out := []map[string]any{}
		for _, a := range assets {
			if (*status == "" || string(a.Status) == *status) && (*holder == "" || a.HolderID == *holder) {
				row, err := dynamo.Fields(a)
				if err != nil {
					return err
				}
				out = append(out, row)
			}
		}
		return runtime.PrintJSON(out)
	}
	expiring := runtime.Operator("warranty-expiring", "Print assets whose warranty ends within a window as a table", cobra.NoArgs, nil)
	within := expiring.Flags().String("within", "30d", "window from now, such as 30d or 36h")
	expiring.RunE = func(cmd *cobra.Command, _ []string) error {
		window, err := domain.ParseWindow(*within)
		if err != nil {
			return err
		}
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		assets, err := c.Store.All(cmd.Context())
		if err != nil {
			return err
		}
		w := tabwriter.NewWriter(os.Stdout, 0, 0, 2, ' ', 0)
		fmt.Fprintln(w, "ID\tTAG\tMODEL\tHOLDER\tWARRANTY END")
		for _, a := range domain.WarrantyExpiring(assets, time.Now(), window) {
			fmt.Fprintf(w, "%s\t%s\t%s\t%s\t%s\n", a.ID, a.Tag, a.Model, a.HolderID, a.WarrantyEnd.Format("2006-01-02"))
		}
		return w.Flush()
	}
	return runtime.NewRoot("zeta-asset", "Asset service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.Operator("seed", "Create the sample assets", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			created, err := c.Seed(ctx)
			if err != nil {
				return err
			}
			fmt.Printf("seeded %d assets\n", created)
			return nil
		}),
		runtime.Operator("get <id>", "Print an asset and its history as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			asset, err := c.Store.Get(ctx, args[0])
			if err != nil {
				return err
			}
			history, err := c.Store.History(ctx, args[0])
			if err != nil {
				return err
			}
			row, err := dynamo.Fields(asset)
			if err != nil {
				return err
			}
			rows := make([]map[string]any, 0, len(history))
			for _, h := range history {
				entry, err := dynamo.Fields(h)
				if err != nil {
					return err
				}
				rows = append(rows, entry)
			}
			return runtime.PrintJSON(map[string]any{"asset": row, "history": rows})
		}),
		list,
		expiring,
	)
}
