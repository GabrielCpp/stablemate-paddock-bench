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
	list := runtime.Operator("list", "Print attachments as JSON", cobra.NoArgs, nil)
	owner := list.Flags().String("owner", "", "only attachments of this owner id")
	scan := list.Flags().String("scan", "", "only attachments with this scan status")
	list.RunE = func(cmd *cobra.Command, _ []string) error {
		env, err := runtime.LoadEnv()
		if err != nil {
			return err
		}
		c, err := NewContainer(cmd.Context(), env.Settings, env.Logger)
		if err != nil {
			return err
		}
		rows, err := c.Store.All(cmd.Context())
		if err != nil {
			return err
		}
		out := []map[string]any{}
		for _, a := range rows {
			if (*owner == "" || a.OwnerID == *owner) && (*scan == "" || string(a.ScanStatus) == *scan) {
				row, err := dynamo.Fields(a)
				if err != nil {
					return err
				}
				out = append(out, row)
			}
		}
		return runtime.PrintJSON(out)
	}
	return runtime.NewRoot("zeta-attachment", "Attachment service",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.HandleCommand([]string{"scan"}, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			scan, err := c.ScanRunner()
			if err != nil {
				return nil, err
			}
			return map[string]runtime.Runner{"scan": scan}, nil
		}),
		runtime.Operator("seed", "Store the sample attachments", cobra.NoArgs, func(ctx context.Context, env runtime.Env, _ []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			created, err := c.Seed(ctx)
			if err != nil {
				return err
			}
			fmt.Printf("seeded %d attachments\n", created)
			return nil
		}),
		runtime.Operator("get <id>", "Print an attachment as JSON", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			a, err := c.Store.Get(ctx, args[0])
			if err != nil {
				return err
			}
			row, err := dynamo.Fields(a)
			if err != nil {
				return err
			}
			return runtime.PrintJSON(row)
		}),
		runtime.Operator("scan-status <id>", "Print the scan status of an attachment", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			a, err := c.Store.Get(ctx, args[0])
			if err != nil {
				return err
			}
			return runtime.PrintJSON(map[string]any{"id": a.ID, "file_name": a.FileName, "uploaded": a.Uploaded, "scan_status": a.ScanStatus, "scanned_at": a.ScannedAt})
		}),
		list,
	)
}
