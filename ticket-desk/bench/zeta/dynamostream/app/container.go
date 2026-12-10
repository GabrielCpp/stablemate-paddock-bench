package app

import (
	"context"
	"log/slog"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodbstreams"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"

	"example.com/zeta/dynamostream/checkpoint"
	"example.com/zeta/dynamostream/handlers"
	"example.com/zeta/dynamostream/stream"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/config"
	dynamo "example.com/zeta/internal/store"
)

const checkpointsTable = "checkpoints"

type Container struct {
	Settings config.Settings
	Logger   *slog.Logger
	Pollers  map[string]*stream.Poller
}

func NewContainer(ctx context.Context, settings config.Settings, logger *slog.Logger) (*Container, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return nil, err
	}
	tables := dynamodb.NewFromConfig(awsCfg)
	streams := dynamodbstreams.NewFromConfig(awsCfg)
	publisher := bus.NewEventBridge(eventbridge.NewFromConfig(awsCfg), settings.EventBusName)
	checkpoints := settings.Table(checkpointsTable)

	poller := func(scope, table string, handle func(context.Context, stream.Record) error) *stream.Poller {
		return stream.NewPoller(streams, tables, settings.Table(table), checkpoint.New(tables, checkpoints, scope),
			settings.StreamPollInterval, logger, handle)
	}
	ticketsTable := dynamo.NewTable(tables, settings.Table("tickets"))
	return &Container{
		Settings: settings,
		Logger:   logger,
		Pollers: map[string]*stream.Poller{
			"tickets": poller("tickets", "tickets", handlers.NewTickets(publisher, handlers.TableLoader{Table: ticketsTable}, logger).Handle),
			"users":   poller("users", "users", handlers.NewUsers(publisher, logger).Handle),
			"assets":  poller("assets", "assets", handlers.NewAssets(publisher, logger).Handle),
		},
	}, nil
}

func CheckpointsInput(settings config.Settings) *dynamodb.CreateTableInput {
	return checkpoint.TableInput(settings.Table(checkpointsTable))
}
