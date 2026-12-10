package bootstrap

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"io"
	"strings"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	ebtypes "github.com/aws/aws-sdk-go-v2/service/eventbridge/types"
	"github.com/aws/aws-sdk-go-v2/service/s3"
	s3types "github.com/aws/aws-sdk-go-v2/service/s3/types"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
	sqstypes "github.com/aws/aws-sdk-go-v2/service/sqs/types"

	assetstore "example.com/zeta/asset/store"
	attachmentstore "example.com/zeta/attachment/store"
	auditstore "example.com/zeta/audit/store"
	dynamostreamapp "example.com/zeta/dynamostream/app"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/bus"
	"example.com/zeta/internal/config"
	dynamo "example.com/zeta/internal/store"
	knowledgestore "example.com/zeta/knowledge/store"
	notificationsstore "example.com/zeta/notifications/store"
	reportingstore "example.com/zeta/reporting/store"
	slastore "example.com/zeta/sla/store"
	ticketstore "example.com/zeta/ticket/store"
	userstore "example.com/zeta/user/store"
)

const (
	maxReceiveCount = 5
	tapConsumer     = "notifications-tap"
)

type Route struct {
	Consumer string
	Sources  []string
	Details  []string
}

var Routes = []Route{
	{
		Consumer: "notifications",
		Sources:  []string{bus.SourceDynamoStream, bus.SourceSla, bus.SourceReporting, bus.SourceNotifications},
		Details: []string{
			bus.DetailTicketChanged, bus.DetailAssetChanged, bus.DetailSlaBreachWarning,
			bus.DetailSlaBreached, bus.DetailReportReady, bus.DetailNotificationRequested,
		},
	},
	{Consumer: "sla", Sources: []string{bus.SourceDynamoStream}, Details: []string{bus.DetailTicketChanged}},
	{Consumer: "sla_escalate", Sources: []string{bus.SourceSla}, Details: []string{bus.DetailSlaBreached}},
	{Consumer: "knowledge", Sources: []string{bus.SourceDynamoStream}, Details: []string{bus.DetailTicketChanged}},
	{Consumer: "attachment", Sources: []string{bus.SourceAttachment}, Details: []string{bus.DetailObjectCreated}},
	{
		Consumer: "audit",
		Sources:  []string{bus.SourceDynamoStream, bus.SourceSla, bus.SourceReporting, bus.SourceNotifications},
		Details: []string{
			bus.DetailTicketChanged, bus.DetailUserChanged, bus.DetailAssetChanged, bus.DetailSlaBreachWarning,
			bus.DetailSlaBreached, bus.DetailNotificationSent, bus.DetailReportReady,
		},
	},
	{
		Consumer: tapConsumer,
		Sources:  []string{bus.SourceDynamoStream, bus.SourceSla, bus.SourceReporting, bus.SourceNotifications},
		Details: []string{
			bus.DetailTicketChanged, bus.DetailUserChanged, bus.DetailAssetChanged, bus.DetailSlaBreachWarning,
			bus.DetailSlaBreached, bus.DetailNotificationSent, bus.DetailNotificationRequested, bus.DetailReportReady,
		},
	},
}

func QueueName(consumer string) string {
	return "zeta-" + strings.ReplaceAll(consumer, "_", "-")
}

func Tables(settings config.Settings) []*dynamodb.CreateTableInput {
	t := settings.Table
	return []*dynamodb.CreateTableInput{
		ticketstore.Spec(t("tickets")).Input(),
		userstore.UserSpec(t("users")).Input(),
		userstore.TeamSpec(t("teams")).Input(),
		notificationsstore.NotificationsSpec(t("notifications")).Input(),
		notificationsstore.DevicesSpec(t("devices")).Input(),
		assetstore.Spec(t("assets")).Input(),
		slastore.TimersSpec(t("sla_timers")).Input(),
		slastore.PoliciesSpec(t("sla_policies")).Input(),
		knowledgestore.Spec(t("articles")).Input(),
		attachmentstore.Spec(t("attachments")).Input(),
		auditstore.Spec(t("audit_events")).Input(),
		reportingstore.Spec(t("reports")).Input(),
		dynamostreamapp.CheckpointsInput(settings),
	}
}

func EachTable(ctx context.Context, settings config.Settings, do func(*dynamodb.Client, *dynamodb.CreateTableInput) error) (aws.Config, error) {
	awsCfg, err := awsx.Load(ctx, settings)
	if err != nil {
		return awsCfg, err
	}
	tables := dynamodb.NewFromConfig(awsCfg)
	for _, input := range Tables(settings) {
		if err := do(tables, input); err != nil {
			return awsCfg, fmt.Errorf("table %s: %w", aws.ToString(input.TableName), err)
		}
	}
	return awsCfg, nil
}

func Setup(ctx context.Context, settings config.Settings, out io.Writer) error {
	awsCfg, err := EachTable(ctx, settings, func(tables *dynamodb.Client, input *dynamodb.CreateTableInput) error {
		if err := dynamo.EnsureTable(ctx, tables, input); err != nil {
			return err
		}
		fmt.Fprintf(out, "table %s ready\n", aws.ToString(input.TableName))
		return nil
	})
	if err != nil {
		return err
	}

	objects := s3.NewFromConfig(awsCfg, func(o *s3.Options) { o.UsePathStyle = true })
	if err := ensureBucket(ctx, objects, settings.S3BucketAttachments); err != nil {
		return err
	}
	fmt.Fprintf(out, "bucket %s ready\n", settings.S3BucketAttachments)

	events := eventbridge.NewFromConfig(awsCfg)
	if err := ensureBus(ctx, events, settings.EventBusName); err != nil {
		return err
	}
	fmt.Fprintf(out, "event bus %s ready\n", settings.EventBusName)

	queues := sqs.NewFromConfig(awsCfg)
	arns := map[string]string{}
	for _, route := range Routes {
		url, arn, err := ensureConsumerQueue(ctx, queues, route.Consumer)
		if err != nil {
			return err
		}
		arns[route.Consumer] = arn
		fmt.Fprintf(out, "queue %s ready at %s\n", QueueName(route.Consumer), url)
	}

	for _, route := range Routes {
		if err := ensureRule(ctx, events, settings.EventBusName, route, arns[route.Consumer]); err != nil {
			return err
		}
		fmt.Fprintf(out, "rule to-%s routes %s\n", route.Consumer, strings.Join(route.Details, ", "))
	}

	if err := ensureS3Rule(ctx, events, arns["attachment"], settings.S3BucketAttachments); err != nil {
		return err
	}
	fmt.Fprintf(out, "rule s3-objects-to-attachment routes %s on the default bus\n", bus.DetailObjectCreated)
	return nil
}

func ensureBucket(ctx context.Context, client *s3.Client, name string) error {
	_, err := client.CreateBucket(ctx, &s3.CreateBucketInput{Bucket: aws.String(name)})
	if err != nil {
		var owned *s3types.BucketAlreadyOwnedByYou
		var exists *s3types.BucketAlreadyExists
		if !errors.As(err, &owned) && !errors.As(err, &exists) {
			return fmt.Errorf("bucket %s: %w", name, err)
		}
	}
	_, err = client.PutBucketNotificationConfiguration(ctx, &s3.PutBucketNotificationConfigurationInput{
		Bucket:                    aws.String(name),
		NotificationConfiguration: &s3types.NotificationConfiguration{EventBridgeConfiguration: &s3types.EventBridgeConfiguration{}},
	})
	if err != nil {
		return fmt.Errorf("bucket %s notifications: %w", name, err)
	}
	return nil
}

func ensureBus(ctx context.Context, client *eventbridge.Client, name string) error {
	_, err := client.CreateEventBus(ctx, &eventbridge.CreateEventBusInput{Name: aws.String(name)})
	var exists *ebtypes.ResourceAlreadyExistsException
	if err != nil && !errors.As(err, &exists) {
		return fmt.Errorf("event bus %s: %w", name, err)
	}
	return nil
}

func ensureConsumerQueue(ctx context.Context, client *sqs.Client, consumer string) (string, string, error) {
	name := QueueName(consumer)
	if consumer == tapConsumer {
		return ensureQueue(ctx, client, name, map[string]string{"MessageRetentionPeriod": "86400"})
	}
	_, dlqARN, err := ensureQueue(ctx, client, name+"-dlq", nil)
	if err != nil {
		return "", "", err
	}
	redrive, err := json.Marshal(map[string]any{"deadLetterTargetArn": dlqARN, "maxReceiveCount": maxReceiveCount})
	if err != nil {
		return "", "", err
	}
	return ensureQueue(ctx, client, name, map[string]string{
		"VisibilityTimeout": "60",
		"RedrivePolicy":     string(redrive),
	})
}

func ensureQueue(ctx context.Context, client *sqs.Client, name string, attrs map[string]string) (string, string, error) {
	created, err := client.CreateQueue(ctx, &sqs.CreateQueueInput{QueueName: aws.String(name), Attributes: attrs})
	if err != nil {
		return "", "", fmt.Errorf("queue %s: %w", name, err)
	}
	got, err := client.GetQueueAttributes(ctx, &sqs.GetQueueAttributesInput{
		QueueUrl:       created.QueueUrl,
		AttributeNames: []sqstypes.QueueAttributeName{sqstypes.QueueAttributeNameQueueArn},
	})
	if err != nil {
		return "", "", fmt.Errorf("queue %s: %w", name, err)
	}
	return aws.ToString(created.QueueUrl), got.Attributes[string(sqstypes.QueueAttributeNameQueueArn)], nil
}

func ensureRule(ctx context.Context, client *eventbridge.Client, busName string, route Route, targetARN string) error {
	pattern, err := json.Marshal(map[string]any{"source": route.Sources, "detail-type": route.Details})
	if err != nil {
		return err
	}
	return putRule(ctx, client, busName, "to-"+route.Consumer, string(pattern), targetARN)
}

func ensureS3Rule(ctx context.Context, client *eventbridge.Client, targetARN, bucket string) error {
	pattern, err := json.Marshal(map[string]any{
		"source":      []string{bus.SourceS3},
		"detail-type": []string{bus.DetailObjectCreated},
		"detail":      map[string]any{"bucket": map[string]any{"name": []string{bucket}}},
	})
	if err != nil {
		return err
	}
	return putRule(ctx, client, "default", "s3-objects-to-attachment", string(pattern), targetARN)
}

func putRule(ctx context.Context, client *eventbridge.Client, busName, name, pattern, targetARN string) error {
	if _, err := client.PutRule(ctx, &eventbridge.PutRuleInput{
		Name:         aws.String(name),
		EventBusName: aws.String(busName),
		EventPattern: aws.String(pattern),
		State:        ebtypes.RuleStateEnabled,
	}); err != nil {
		return fmt.Errorf("rule %s: %w", name, err)
	}
	out, err := client.PutTargets(ctx, &eventbridge.PutTargetsInput{
		Rule:         aws.String(name),
		EventBusName: aws.String(busName),
		Targets:      []ebtypes.Target{{Id: aws.String("queue"), Arn: aws.String(targetARN)}},
	})
	if err != nil {
		return fmt.Errorf("targets for %s: %w", name, err)
	}
	if out.FailedEntryCount > 0 {
		return fmt.Errorf("targets for %s: %s", name, aws.ToString(out.FailedEntries[0].ErrorMessage))
	}
	return nil
}
