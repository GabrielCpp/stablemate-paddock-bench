package member_test

import (
	"context"
	"errors"
	"testing"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
	"go.uber.org/zap/zaptest"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/member"
	"example.com/expense-split/api/internal/core/services/member/mocks"
	"example.com/expense-split/api/internal/io/db"
)

func Test_Service_Add_ShouldHandleAddScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnMemberWithStableID_WhenNameIsValid", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()

		var captured domain.Member
		repo.EXPECT().
			Set(mock.Anything, mock.Anything).
			Run(func(_ context.Context, m domain.Member) { captured = m }).
			Return(nil).
			Once()

		svc := member.NewService(repo, groupRepo, logger)
		m, err := svc.Add(t.Context(), "group-1", "Alice")

		require.NoError(t, err)
		require.NotEmpty(t, m.ID)
		require.Equal(t, "group-1", m.GroupID)
		require.Equal(t, "Alice", m.Name)
		require.Equal(t, captured.ID, m.ID)
	})

	t.Run("ShouldReturnErrValidation_WhenNameIsEmpty", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		svc := member.NewService(repo, groupRepo, logger)
		m, err := svc.Add(t.Context(), "group-1", "")

		require.ErrorIs(t, err, member.ErrValidation)
		require.Nil(t, m)
	})

	t.Run("ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := member.NewService(repo, groupRepo, logger)
		m, err := svc.Add(t.Context(), "missing", "Alice")

		require.ErrorIs(t, err, member.ErrGroupNotFound)
		require.Nil(t, m)
	})

	t.Run("ShouldReturnUnderlyingError_WhenGroupLookupFailsForNonNotFoundReason", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		infraErr := errors.New("firestore: deadline exceeded")
		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		svc := member.NewService(repo, groupRepo, logger)
		m, err := svc.Add(t.Context(), "group-1", "Alice")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, member.ErrGroupNotFound)
		require.Nil(t, m)
	})
}

func Test_Service_List_ShouldHandleListScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnAllMembers_WhenAddedAcrossSeparateCalls", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		want := []domain.Member{
			{ID: "member-1", GroupID: "group-1", Name: "Alice"},
			{ID: "member-2", GroupID: "group-1", Name: "Bob"},
		}
		repo.EXPECT().ListByGroup(mock.Anything, "group-1").Return(want, nil).Once()

		svc := member.NewService(repo, groupRepo, logger)
		got, err := svc.List(t.Context(), "group-1")

		require.NoError(t, err)
		require.Equal(t, want, got)
	})

	t.Run("ShouldReturnEmptySlice_WhenGroupHasNoMembers", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		repo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Member{}, nil).Once()

		svc := member.NewService(repo, groupRepo, logger)
		got, err := svc.List(t.Context(), "group-1")

		require.NoError(t, err)
		require.Empty(t, got)
	})

	t.Run("ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := member.NewService(repo, groupRepo, logger)
		got, err := svc.List(t.Context(), "missing")

		require.ErrorIs(t, err, member.ErrGroupNotFound)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnErrValidation_WhenGroupIDIsEmpty", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		svc := member.NewService(repo, groupRepo, logger)
		got, err := svc.List(t.Context(), "   ")

		require.ErrorIs(t, err, member.ErrValidation)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnUnderlyingError_WhenGroupLookupFailsForNonNotFoundReason", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		infraErr := errors.New("firestore: deadline exceeded")
		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		svc := member.NewService(repo, groupRepo, logger)
		got, err := svc.List(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, member.ErrGroupNotFound)
		require.Nil(t, got)
	})

	t.Run("ShouldReturnTwoDistinctMembers_WhenSameNameAddedTwice", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		want := []domain.Member{
			{ID: "member-1", GroupID: "group-1", Name: "Alice"},
			{ID: "member-2", GroupID: "group-1", Name: "Alice"},
		}
		repo.EXPECT().ListByGroup(mock.Anything, "group-1").Return(want, nil).Once()

		svc := member.NewService(repo, groupRepo, logger)
		got, err := svc.List(t.Context(), "group-1")

		require.NoError(t, err)
		require.Len(t, got, 2)
		require.NotEqual(t, got[0].ID, got[1].ID)
		require.Equal(t, got[0].Name, got[1].Name)
	})
}

func Test_Service_IsMember_ShouldHandleLookupScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnTrue_WhenMemberBelongsToGroup", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		repo.EXPECT().Get(mock.Anything, "member-1").Return(&domain.Member{ID: "member-1", GroupID: "group-1"}, nil).Once()

		svc := member.NewService(repo, groupRepo, logger)
		ok, err := svc.IsMember(t.Context(), "group-1", "member-1")

		require.NoError(t, err)
		require.True(t, ok)
	})

	t.Run("ShouldReturnFalse_WhenMemberBelongsToADifferentGroup", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		repo.EXPECT().Get(mock.Anything, "member-1").Return(&domain.Member{ID: "member-1", GroupID: "other-group"}, nil).Once()

		svc := member.NewService(repo, groupRepo, logger)
		ok, err := svc.IsMember(t.Context(), "group-1", "member-1")

		require.NoError(t, err)
		require.False(t, ok)
	})

	t.Run("ShouldReturnFalse_WhenMemberDoesNotExist", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		repo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := member.NewService(repo, groupRepo, logger)
		ok, err := svc.IsMember(t.Context(), "group-1", "missing")

		require.NoError(t, err)
		require.False(t, ok)
	})

	t.Run("ShouldReturnUnderlyingError_WhenRepositoryFailsForNonNotFoundReason", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)

		infraErr := errors.New("firestore: deadline exceeded")
		repo.EXPECT().Get(mock.Anything, "member-1").Return(nil, infraErr).Once()

		svc := member.NewService(repo, groupRepo, logger)
		ok, err := svc.IsMember(t.Context(), "group-1", "member-1")

		require.ErrorIs(t, err, infraErr)
		require.False(t, ok)
	})
}
