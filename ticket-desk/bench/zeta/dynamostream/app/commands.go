package app

import (
	"context"
	"log/slog"

	"github.com/spf13/cobra"

	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
)

var handlerNames = []string{"assets", "tickets", "users"}

func NewRootCmd() *cobra.Command {
	return runtime.NewRoot("zeta-dynamostream", "Turns table changes into bus events",
		runtime.HandleCommand(handlerNames, func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			runners := make(map[string]runtime.Runner, len(c.Pollers))
			for name, poller := range c.Pollers {
				runners[name] = poller.Run
			}
			return runners, nil
		}),
	)
}
