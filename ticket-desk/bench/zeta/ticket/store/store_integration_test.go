//go:build integration

package store_test

import (
	"context"
	"fmt"
	"testing"
	"time"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/stretchr/testify/require"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/awsx"
	"example.com/zeta/internal/config"
	dynamo "example.com/zeta/internal/store"
	"example.com/zeta/ticket/domain"
	"example.com/zeta/ticket/store"
)

func newStore(t *testing.T) *store.Store {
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
	name := fmt.Sprintf("it-tickets-%d", time.Now().UnixNano())
	require.NoError(t, dynamo.EnsureTable(ctx, db, store.Spec(name).Input()))
	t.Cleanup(func() {
		_, _ = db.DeleteTable(ctx, &dynamodb.DeleteTableInput{TableName: aws.String(name)})
	})
	return store.New(db, name)
}

func ticketFor(id, customer string, status domain.Status, at time.Time) domain.Ticket {
	return domain.Ticket{
		ID:         id,
		Title:      "Laptop will not start",
		Category:   domain.CategoryHardware,
		Priority:   domain.PriorityNormal,
		Status:     status,
		CustomerID: customer,
		CreatedAt:  at,
		UpdatedAt:  at,
		Version:    1,
	}
}

func TestTicketLifecycleAgainstTheTable(t *testing.T) {
	ctx := context.Background()
	repo := newStore(t)
	now := time.Now().UTC()

	first, err := repo.NextID(ctx)
	require.NoError(t, err)
	second, err := repo.NextID(ctx)
	require.NoError(t, err)
	require.Equal(t, "TD-1", first)
	require.Equal(t, "TD-2", second)

	ticket := ticketFor(first, "casey", domain.StatusOpen, now)
	comment := domain.NewComment(first, first+"-c1", "casey", "It stays black.", false, now)
	entry := domain.NewHistory(first, 1, "status", "", "open", "casey", now)
	require.NoError(t, repo.Create(ctx, ticket, []domain.Comment{comment}, []domain.History{entry}))
	require.Error(t, repo.Create(ctx, ticket, nil, nil), "a second create must not overwrite")

	got, err := repo.Get(ctx, first)
	require.NoError(t, err)
	require.Equal(t, domain.StatusOpen, got.Status)

	comments, err := repo.Comments(ctx, first)
	require.NoError(t, err)
	require.Len(t, comments, 1)
	history, err := repo.History(ctx, first)
	require.NoError(t, err)
	require.Len(t, history, 1)

	_, err = repo.Get(ctx, "TD-404")
	require.True(t, apperr.Is(err, apperr.KindNotFound))

	mine, err := repo.ByCustomer(ctx, "casey")
	require.NoError(t, err)
	require.Len(t, mine, 1)
	open, err := repo.ByStatus(ctx, domain.StatusOpen)
	require.NoError(t, err)
	require.Len(t, open, 1)
}

func TestSaveRejectsAStaleVersion(t *testing.T) {
	ctx := context.Background()
	repo := newStore(t)
	now := time.Now().UTC()
	ticket := ticketFor("TD-1", "casey", domain.StatusOpen, now)
	require.NoError(t, repo.Create(ctx, ticket, nil, nil))

	stored, err := repo.Get(ctx, "TD-1")
	require.NoError(t, err)
	moved := stored
	moved.Status = domain.StatusTriaged
	moved.AssigneeID = "alex"
	moved.UpdatedAt = now.Add(time.Minute)
	require.NoError(t, repo.Save(ctx, stored, moved, nil, nil))

	again := stored
	again.Status = domain.StatusInProgress
	err = repo.Save(ctx, stored, again, nil, nil)
	require.Error(t, err, "the second writer saw version %d", stored.Version)

	final, err := repo.Get(ctx, "TD-1")
	require.NoError(t, err)
	require.Equal(t, domain.StatusTriaged, final.Status)
	require.EqualValues(t, stored.Version+1, final.Version)

	assigned, err := repo.ByAssignee(ctx, "alex")
	require.NoError(t, err)
	require.Len(t, assigned, 1)
	triaged, err := repo.ByStatus(ctx, domain.StatusTriaged)
	require.NoError(t, err)
	require.Len(t, triaged, 1)
	stillOpen, err := repo.ByStatus(ctx, domain.StatusOpen)
	require.NoError(t, err)
	require.Empty(t, stillOpen)
}
