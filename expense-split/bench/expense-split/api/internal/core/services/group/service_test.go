package group_test

import (
	"context"
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
	"go.uber.org/zap/zaptest"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/group"
	"example.com/expense-split/api/internal/core/services/group/mocks"
	"example.com/expense-split/api/internal/io/db"
)

func Test_Service_Create_ShouldHandleCreateScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnGroupWithStableID_WhenNameIsValid", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		var captured domain.Group
		repo.EXPECT().
			Set(mock.Anything, mock.Anything).
			Run(func(_ context.Context, g domain.Group) { captured = g }).
			Return(nil).
			Once()

		svc := group.NewService(repo, logger)
		g, err := svc.Create(t.Context(), "Trip to Japan")

		require.NoError(t, err)
		require.NotEmpty(t, g.ID)
		require.Equal(t, "Trip to Japan", g.Name)
		require.Equal(t, captured.ID, g.ID)
	})

	t.Run("ShouldPreserveNameExactly_WhenNameHasInternalWhitespace", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		repo.EXPECT().Set(mock.Anything, mock.Anything).Return(nil).Once()

		svc := group.NewService(repo, logger)
		g, err := svc.Create(t.Context(), "  Trip  to Japan  ")

		require.NoError(t, err)
		require.Equal(t, "  Trip  to Japan  ", g.Name)
	})

	t.Run("ShouldReturnUTCMicrosecondTruncatedTimestamps_WhenGroupIsCreated", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		repo.EXPECT().Set(mock.Anything, mock.Anything).Return(nil).Once()

		svc := group.NewService(repo, logger)
		g, err := svc.Create(t.Context(), "Trip to Japan")

		require.NoError(t, err)
		require.Equal(t, time.UTC, g.CreatedAt.Location())
		require.Zero(t, g.CreatedAt.Nanosecond()%1000)
		require.Equal(t, g.CreatedAt, g.UpdatedAt)
	})

	t.Run("ShouldGenerateDistinctIDs_WhenNamesAreIdentical", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		repo.EXPECT().Set(mock.Anything, mock.Anything).Return(nil).Twice()

		svc := group.NewService(repo, logger)
		g1, err1 := svc.Create(t.Context(), "Same Name")
		g2, err2 := svc.Create(t.Context(), "Same Name")

		require.NoError(t, err1)
		require.NoError(t, err2)
		require.NotEqual(t, g1.ID, g2.ID)
	})

	t.Run("ShouldReturnErrValidation_WhenNameIsEmpty", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)

		svc := group.NewService(repo, logger)
		g, err := svc.Create(t.Context(), "")

		require.ErrorIs(t, err, group.ErrValidation)
		require.Nil(t, g)
	})

	t.Run("ShouldReturnErrValidation_WhenNameIsWhitespaceOnly", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)

		svc := group.NewService(repo, logger)
		g, err := svc.Create(t.Context(), "   \t  ")

		require.ErrorIs(t, err, group.ErrValidation)
		require.Nil(t, g)
	})
}

func Test_Service_Get_ShouldHandleGetScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnGroup_WhenFound", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		want := &domain.Group{ID: "group-1", Name: "Trip"}
		repo.EXPECT().Get(mock.Anything, "group-1").Return(want, nil).Once()

		svc := group.NewService(repo, logger)
		got, err := svc.Get(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, want, got)
	})

	t.Run("ShouldReturnErrNotFound_WhenMissing", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		repo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := group.NewService(repo, logger)
		got, err := svc.Get(t.Context(), "missing")

		require.ErrorIs(t, err, group.ErrNotFound)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnUnderlyingError_WhenRepositoryFailsForNonNotFoundReason", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		infraErr := errors.New("firestore: deadline exceeded")
		repo.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		svc := group.NewService(repo, logger)
		got, err := svc.Get(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, group.ErrNotFound)
		require.Nil(t, got)
	})
}
