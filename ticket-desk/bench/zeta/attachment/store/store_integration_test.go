//go:build integration

package store_test

import (
	"context"
	"fmt"
	"testing"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/s3"
	"github.com/stretchr/testify/require"

	"example.com/zeta/attachment/domain"
	"example.com/zeta/attachment/store"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/config"
	dynamo "example.com/zeta/internal/store"
)

type harness struct {
	repo    *store.Store
	objects *store.Objects
}

func newHarness(t *testing.T) harness {
	t.Helper()
	settings, err := config.Load()
	require.NoError(t, err)
	if settings.AWSEndpointURL == "" {
		t.Skip("AWS_ENDPOINT_URL is not set")
	}
	ctx := context.Background()
	cfg, err := awsx.Load(ctx, settings)
	require.NoError(t, err)
	db := dynamodb.NewFromConfig(cfg)
	suffix := time.Now().UnixNano()
	table := fmt.Sprintf("it-attachments-%d", suffix)
	require.NoError(t, dynamo.EnsureTable(ctx, db, store.Spec(table).Input()))

	client := s3.NewFromConfig(cfg, func(o *s3.Options) {
		o.UsePathStyle = true
		o.ResponseChecksumValidation = aws.ResponseChecksumValidationWhenRequired
	})
	bucket := fmt.Sprintf("it-attachments-%d", suffix)
	_, err = client.CreateBucket(ctx, &s3.CreateBucketInput{Bucket: aws.String(bucket)})
	require.NoError(t, err)

	t.Cleanup(func() {
		_, _ = db.DeleteTable(ctx, &dynamodb.DeleteTableInput{TableName: aws.String(table)})
		listed, err := client.ListObjectsV2(ctx, &s3.ListObjectsV2Input{Bucket: aws.String(bucket)})
		if err == nil {
			for _, object := range listed.Contents {
				_, _ = client.DeleteObject(ctx, &s3.DeleteObjectInput{Bucket: aws.String(bucket), Key: object.Key})
			}
		}
		_, _ = client.DeleteBucket(ctx, &s3.DeleteBucketInput{Bucket: aws.String(bucket)})
	})
	return harness{repo: store.New(db, table), objects: store.NewObjects(client, client, bucket)}
}

func TestUploadScanLifecycle(t *testing.T) {
	ctx := context.Background()
	f := newHarness(t)
	now := time.Now().UTC()

	id, err := f.repo.NextID(ctx)
	require.NoError(t, err)
	require.Equal(t, "AT-1", id)

	key := domain.ObjectKey(domain.OwnerDraft, "casey", id, "boot-log.txt")
	a := domain.Attachment{
		ID:          id,
		OwnerKind:   domain.OwnerDraft,
		OwnerID:     "casey",
		FileName:    "boot-log.txt",
		ContentType: "text/plain",
		S3Key:       key,
		ScanStatus:  domain.ScanPending,
		UploaderID:  "casey",
		Version:     1,
		CreatedAt:   now,
		UpdatedAt:   now,
	}
	require.NoError(t, f.repo.Create(ctx, a))
	require.Error(t, f.repo.Create(ctx, a), "a second create must not overwrite")

	size, present, err := f.objects.Size(ctx, key)
	require.NoError(t, err)
	require.False(t, present)
	require.Zero(t, size)

	body := []byte("dock firmware 1.4 installed\n")
	require.NoError(t, f.objects.Put(ctx, key, "text/plain", body))
	size, present, err = f.objects.Size(ctx, key)
	require.NoError(t, err)
	require.True(t, present)
	require.EqualValues(t, len(body), size)

	head, err := f.objects.Peek(ctx, key, 8)
	require.NoError(t, err)
	require.Equal(t, body[:8], head)

	require.NoError(t, f.repo.MarkUploaded(ctx, id, size, "casey", now))
	scanned, err := f.repo.MarkScanned(ctx, id, domain.ScanClean, "svc:attachment", now)
	require.NoError(t, err)
	require.True(t, scanned)
	scanned, err = f.repo.MarkScanned(ctx, id, domain.ScanBlocked, "svc:attachment", now)
	require.NoError(t, err)
	require.False(t, scanned, "the first verdict stands")

	got, err := f.repo.Get(ctx, id)
	require.NoError(t, err)
	require.True(t, got.Uploaded)
	require.Equal(t, domain.ScanClean, got.ScanStatus)
	require.EqualValues(t, len(body), got.Size)

	owned, err := f.repo.ByOwner(ctx, domain.OwnerDraft, "casey")
	require.NoError(t, err)
	require.Len(t, owned, 1)
	byKey, found, err := f.repo.ByKey(ctx, key)
	require.NoError(t, err)
	require.True(t, found)
	require.Equal(t, id, byKey.ID)

	require.NoError(t, f.objects.Delete(ctx, key))
	_, present, err = f.objects.Size(ctx, key)
	require.NoError(t, err)
	require.False(t, present)
}
