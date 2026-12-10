package reset

import (
	"context"
	"errors"
	"fmt"
	"io"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
	"github.com/aws/aws-sdk-go-v2/service/s3"
	s3types "github.com/aws/aws-sdk-go-v2/service/s3/types"

	"example.com/zeta/devtools/bootstrap"
	"example.com/zeta/devtools/seed"
	"example.com/zeta/internal/config"
)

const tableWait = 2 * time.Minute

func Run(ctx context.Context, settings config.Settings, out io.Writer) error {
	awsCfg, err := bootstrap.EachTable(ctx, settings, func(tables *dynamodb.Client, input *dynamodb.CreateTableInput) error {
		return dropTable(ctx, tables, aws.ToString(input.TableName))
	})
	if err != nil {
		return err
	}
	if err := bootstrap.Setup(ctx, settings, out); err != nil {
		return err
	}

	objects := s3.NewFromConfig(awsCfg, func(o *s3.Options) { o.UsePathStyle = true })
	removed, err := emptyBucket(ctx, objects, settings.S3BucketAttachments)
	if err != nil {
		return err
	}
	fmt.Fprintf(out, "bucket %s emptied: %d objects removed\n", settings.S3BucketAttachments, removed)

	return seed.Run(ctx, settings, out)
}

func dropTable(ctx context.Context, client *dynamodb.Client, name string) error {
	_, err := client.DeleteTable(ctx, &dynamodb.DeleteTableInput{TableName: aws.String(name)})
	if err != nil {
		var missing *types.ResourceNotFoundException
		if errors.As(err, &missing) {
			return nil
		}
		return err
	}
	waiter := dynamodb.NewTableNotExistsWaiter(client)
	return waiter.Wait(ctx, &dynamodb.DescribeTableInput{TableName: aws.String(name)}, tableWait)
}

func emptyBucket(ctx context.Context, client *s3.Client, bucket string) (int, error) {
	removed := 0
	pages := s3.NewListObjectsV2Paginator(client, &s3.ListObjectsV2Input{Bucket: aws.String(bucket)})
	for pages.HasMorePages() {
		page, err := pages.NextPage(ctx)
		if err != nil {
			return removed, fmt.Errorf("bucket %s: %w", bucket, err)
		}
		if len(page.Contents) == 0 {
			continue
		}
		ids := make([]s3types.ObjectIdentifier, 0, len(page.Contents))
		for _, object := range page.Contents {
			ids = append(ids, s3types.ObjectIdentifier{Key: object.Key})
		}
		res, err := client.DeleteObjects(ctx, &s3.DeleteObjectsInput{
			Bucket: aws.String(bucket),
			Delete: &s3types.Delete{Objects: ids, Quiet: aws.Bool(true)},
		})
		if err != nil {
			return removed, fmt.Errorf("bucket %s: %w", bucket, err)
		}
		if len(res.Errors) > 0 {
			return removed, fmt.Errorf("bucket %s: %s", bucket, aws.ToString(res.Errors[0].Message))
		}
		removed += len(ids)
	}
	return removed, nil
}
