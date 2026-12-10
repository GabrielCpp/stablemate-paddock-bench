package seed

import (
	"context"
	"fmt"
	"io"

	assetapp "example.com/zeta/asset/app"
	attachmentapp "example.com/zeta/attachment/app"
	"example.com/zeta/internal/config"
	"example.com/zeta/internal/logging"
	knowledgeapp "example.com/zeta/knowledge/app"
	notificationsapp "example.com/zeta/notifications/app"
	slaapp "example.com/zeta/sla/app"
	ticketapp "example.com/zeta/ticket/app"
	userapp "example.com/zeta/user/app"
)

func Run(ctx context.Context, settings config.Settings, out io.Writer) error {
	logger := logging.New(io.Discard, settings.LogLevel)
	if err := settings.Require("SERVICE_TOKEN"); err != nil {
		return err
	}

	users, err := userapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("user: %w", err)
	}
	userCount, teamCount, err := users.Seed(ctx)
	if err != nil {
		return fmt.Errorf("user: %w", err)
	}
	fmt.Fprintf(out, "users: %d created, teams: %d created\n", userCount, teamCount)

	tickets, err := ticketapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("ticket: %w", err)
	}
	ticketCount, err := tickets.Seed(ctx)
	if err != nil {
		return fmt.Errorf("ticket: %w", err)
	}
	fmt.Fprintf(out, "tickets: %d created\n", ticketCount)

	assets, err := assetapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("asset: %w", err)
	}
	assetCount, err := assets.Seed(ctx)
	if err != nil {
		return fmt.Errorf("asset: %w", err)
	}
	fmt.Fprintf(out, "assets: %d created\n", assetCount)

	sla, err := slaapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("sla: %w", err)
	}
	timerCount, err := sla.Seed(ctx)
	if err != nil {
		return fmt.Errorf("sla: %w", err)
	}
	fmt.Fprintf(out, "sla: timers for %d tickets created\n", timerCount)

	knowledge, err := knowledgeapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("knowledge: %w", err)
	}
	articleCount, err := knowledge.Seed(ctx)
	if err != nil {
		return fmt.Errorf("knowledge: %w", err)
	}
	fmt.Fprintf(out, "articles: %d created\n", articleCount)

	attachments, err := attachmentapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("attachment: %w", err)
	}
	attachmentCount, err := attachments.Seed(ctx)
	if err != nil {
		return fmt.Errorf("attachment: %w", err)
	}
	fmt.Fprintf(out, "attachments: %d created\n", attachmentCount)

	notifications, err := notificationsapp.NewContainer(ctx, settings, logger)
	if err != nil {
		return fmt.Errorf("notifications: %w", err)
	}
	if err := notifications.Seed(ctx); err != nil {
		return fmt.Errorf("notifications: %w", err)
	}
	fmt.Fprintln(out, "devices: 1 registered")
	return nil
}
