package app

import (
	"context"
	"fmt"
	"log/slog"

	"github.com/spf13/cobra"
	"google.golang.org/protobuf/encoding/protojson"

	mobilev1 "example.com/zeta/gen/go/mobilegateway/v1"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/runtime"
)

func NewRootCmd() *cobra.Command {
	return runtime.NewRoot("zeta-mobile-gateway", "Mobile gateway",
		runtime.ServeCommand(func(ctx context.Context, settings config.Settings, logger *slog.Logger) (runtime.Runner, error) {
			c, err := NewContainer(ctx, settings, logger)
			if err != nil {
				return nil, err
			}
			return c.ServeRunner(), nil
		}),
		runtime.Operator("seed", "Nothing to seed, the gateway owns no data", cobra.NoArgs, func(context.Context, runtime.Env, []string) error {
			fmt.Println("seeded 0 rows")
			return nil
		}),
		runtime.Operator("get <ticket-id>", "Print a ticket detail screen as the caller named by SERVICE_TOKEN", cobra.ExactArgs(1), func(ctx context.Context, env runtime.Env, args []string) error {
			c, err := NewContainer(ctx, env.Settings, env.Logger)
			if err != nil {
				return err
			}
			res, err := c.Service.GetTicketDetail(auth.AsService(ctx, env.Settings.ServiceToken.Reveal(), "mobile-gateway"), &mobilev1.GetTicketDetailRequest{TicketId: args[0]})
			if err != nil {
				return err
			}
			fmt.Println(protojson.Format(res))
			return nil
		}),
	)
}
