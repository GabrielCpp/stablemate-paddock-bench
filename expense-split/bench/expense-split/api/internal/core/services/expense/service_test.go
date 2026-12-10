package expense_test

import (
	"context"
	"errors"
	"testing"
	"time"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"
	"go.uber.org/zap/zaptest"

	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/expense"
	"example.com/expense-split/api/internal/core/services/expense/mocks"
	"example.com/expense-split/api/internal/io/db"
)

func Test_Service_Create_ShouldHandleCreateScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnExpenseWithStableID_WhenInputIsValid", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		membership.EXPECT().IsMember(mock.Anything, "group-1", "member-1").Return(true, nil).Once()

		var captured domain.Expense
		repo.EXPECT().
			Set(mock.Anything, mock.Anything).
			Run(func(_ context.Context, e domain.Expense) { captured = e }).
			Return(nil).
			Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", 1500, "Dinner")

		require.NoError(t, err)
		require.NotEmpty(t, e.ID)
		require.Equal(t, "group-1", e.GroupID)
		require.Equal(t, "member-1", e.PayerID)
		require.Equal(t, int64(1500), e.AmountCents)
		require.Equal(t, "Dinner", e.Description)
		require.Equal(t, captured.ID, e.ID)
	})

	t.Run("ShouldReturnErrValidation_WhenAmountIsZero", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", 0, "Dinner")

		require.ErrorIs(t, err, expense.ErrValidation)
		require.Nil(t, e)
	})

	t.Run("ShouldReportOnlyTheInvalidFields_WhenAmountIsInvalidButOthersAreValid", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", 0, "Dinner")

		var validationErr *expense.ValidationError
		require.ErrorAs(t, err, &validationErr)
		require.Contains(t, validationErr.Fields, "amountCents")
		require.NotContains(t, validationErr.Fields, "payerId")
		require.NotContains(t, validationErr.Fields, "description")
		require.Nil(t, e)
	})

	t.Run("ShouldReturnErrValidation_WhenAmountIsNegative", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", -100, "Dinner")

		require.ErrorIs(t, err, expense.ErrValidation)
		require.Nil(t, e)
	})

	t.Run("ShouldReturnErrValidation_WhenDescriptionIsWhitespaceOnly", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", 1000, "   ")

		require.ErrorIs(t, err, expense.ErrValidation)
		require.Nil(t, e)
	})

	t.Run("ShouldReturnErrValidation_WhenPayerIDIsEmpty", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "", 1000, "Dinner")

		require.ErrorIs(t, err, expense.ErrValidation)
		require.Nil(t, e)
	})

	t.Run("ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		groupRepo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "missing", "member-1", 1000, "Dinner")

		require.ErrorIs(t, err, expense.ErrGroupNotFound)
		require.Nil(t, e)
	})

	t.Run("ShouldReturnErrPayerNotMember_WhenPayerIsNotAMemberOfGroup", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		membership.EXPECT().IsMember(mock.Anything, "group-1", "stranger").Return(false, nil).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "stranger", 1000, "Dinner")

		require.ErrorIs(t, err, expense.ErrPayerNotMember)
		require.Nil(t, e)
	})

	t.Run("ShouldReturnUnderlyingError_WhenGroupLookupFailsForNonNotFoundReason", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		infraErr := errors.New("firestore: deadline exceeded")
		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", 1000, "Dinner")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, expense.ErrGroupNotFound)
		require.Nil(t, e)
	})

	t.Run("ShouldReturnUnderlyingError_WhenMembershipCheckFails", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		infraErr := errors.New("firestore: deadline exceeded")
		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		membership.EXPECT().IsMember(mock.Anything, "group-1", "member-1").Return(false, infraErr).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		e, err := svc.Create(t.Context(), "group-1", "member-1", 1000, "Dinner")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, expense.ErrPayerNotMember)
		require.Nil(t, e)
	})
}

func Test_Service_List_ShouldHandleListScenarios(t *testing.T) {
	logger := zaptest.NewLogger(t)

	t.Run("ShouldReturnExpensesNewestFirst_WhenGroupHasMultipleExpenses", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		older := domain.Expense{
			ID: "expense-1", GroupID: "group-1", PayerID: "member-1",
			AmountCents: 1500, Description: "Dinner",
			CreatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
			UpdatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		}
		newer := domain.Expense{
			ID: "expense-2", GroupID: "group-1", PayerID: "member-2",
			AmountCents: 2500, Description: "Taxi",
			CreatedAt: time.Date(2024, 1, 2, 0, 0, 0, 0, time.UTC),
			UpdatedAt: time.Date(2024, 1, 2, 0, 0, 0, 0, time.UTC),
		}

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		repo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{newer, older}, nil).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		expenses, err := svc.List(t.Context(), "group-1")

		require.NoError(t, err)
		require.Len(t, expenses, 2)
		require.Equal(t, "expense-2", expenses[0].ID)
		require.Equal(t, "member-2", expenses[0].PayerID)
		require.Equal(t, int64(2500), expenses[0].AmountCents)
		require.Equal(t, "expense-1", expenses[1].ID)
		require.Equal(t, "member-1", expenses[1].PayerID)
		require.Equal(t, int64(1500), expenses[1].AmountCents)
	})

	t.Run("ShouldReturnEmptyList_WhenGroupHasNoExpenses", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(&domain.Group{ID: "group-1"}, nil).Once()
		repo.EXPECT().ListByGroup(mock.Anything, "group-1").Return([]domain.Expense{}, nil).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		expenses, err := svc.List(t.Context(), "group-1")

		require.NoError(t, err)
		require.NotNil(t, expenses)
		require.Empty(t, expenses)
	})

	t.Run("ShouldReturnErrValidation_WhenGroupIDIsBlank", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		svc := expense.NewService(repo, groupRepo, membership, logger)
		expenses, err := svc.List(t.Context(), "   ")

		require.ErrorIs(t, err, expense.ErrValidation)
		require.Nil(t, expenses)
	})

	t.Run("ShouldReturnErrGroupNotFound_WhenGroupDoesNotExist", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		groupRepo.EXPECT().Get(mock.Anything, "missing").Return(nil, db.ErrNotFound).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		expenses, err := svc.List(t.Context(), "missing")

		require.ErrorIs(t, err, expense.ErrGroupNotFound)
		require.Nil(t, expenses)
	})

	t.Run("ShouldReturnUnderlyingError_WhenGroupLookupFailsForNonNotFoundReason", func(t *testing.T) {
		repo := mocks.NewMockRepository(t)
		groupRepo := mocks.NewMockGroupRepository(t)
		membership := mocks.NewMockMembershipChecker(t)

		infraErr := errors.New("firestore: deadline exceeded")
		groupRepo.EXPECT().Get(mock.Anything, "group-1").Return(nil, infraErr).Once()

		svc := expense.NewService(repo, groupRepo, membership, logger)
		expenses, err := svc.List(t.Context(), "group-1")

		require.ErrorIs(t, err, infraErr)
		require.NotErrorIs(t, err, expense.ErrGroupNotFound)
		require.Nil(t, expenses)
	})
}
