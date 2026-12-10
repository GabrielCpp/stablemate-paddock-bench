package controllers_test

import (
	"bytes"
	"encoding/json"
	"errors"
	"net/http"
	"net/http/httptest"
	"testing"
	"time"

	"github.com/stretchr/testify/mock"
	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/app/controllers"
	"example.com/expense-split/api/internal/app/controllers/mocks"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/member"
	"example.com/expense-split/api/pkg/api"
)

func Test_MembersController_ShouldHandleAddMemberScenarios(t *testing.T) {
	sampleMember := &domain.Member{
		ID:        "member-1",
		GroupID:   "group-1",
		Name:      "Alice",
		CreatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		UpdatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
	}

	t.Run("AddMember_ShouldReturn201WithMember_WhenNameIsValid", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().Add(mock.Anything, "group-1", "Alice").Return(sampleMember, nil).Once()
		c := controllers.NewMembersController(svc)

		body, err := json.Marshal(api.AddMemberRequest{Name: "Alice"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/members", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.AddMember(rr, req, "group-1")

		require.Equal(t, http.StatusCreated, rr.Code)
		var got api.Member
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Equal(t, "member-1", got.Id)
		require.Equal(t, "group-1", got.GroupId)
		require.Equal(t, "Alice", got.Name)
	})

	t.Run("AddMember_ShouldReturn400_WhenNameIsEmpty", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().Add(mock.Anything, "group-1", "").Return(nil, member.ErrValidation).Once()
		c := controllers.NewMembersController(svc)

		body, err := json.Marshal(api.AddMemberRequest{Name: ""})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/members", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.AddMember(rr, req, "group-1")

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})

	t.Run("AddMember_ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().Add(mock.Anything, "missing", "Alice").Return(nil, member.ErrGroupNotFound).Once()
		c := controllers.NewMembersController(svc)

		body, err := json.Marshal(api.AddMemberRequest{Name: "Alice"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/missing/members", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.AddMember(rr, req, "missing")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})

	t.Run("AddMember_ShouldReturn500_WhenServiceFailsUnexpectedly", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().Add(mock.Anything, "group-1", "Alice").Return(nil, errors.New("boom")).Once()
		c := controllers.NewMembersController(svc)

		body, err := json.Marshal(api.AddMemberRequest{Name: "Alice"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/members", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.AddMember(rr, req, "group-1")

		require.Equal(t, http.StatusInternalServerError, rr.Code)
	})

	t.Run("AddMember_ShouldReturn400_WhenBodyIsInvalidJSON", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		c := controllers.NewMembersController(svc)

		req := httptest.NewRequest(http.MethodPost, "/groups/group-1/members", bytes.NewReader([]byte("{")))
		rr := httptest.NewRecorder()

		c.AddMember(rr, req, "group-1")

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})
}

func Test_MembersController_ShouldHandleListMembersScenarios(t *testing.T) {
	t.Run("ListMembers_ShouldReturn200WithMembers_WhenGroupHasMembers", func(t *testing.T) {
		want := []domain.Member{
			{ID: "member-1", GroupID: "group-1", Name: "Alice"},
			{ID: "member-2", GroupID: "group-1", Name: "Bob"},
		}
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().List(mock.Anything, "group-1").Return(want, nil).Once()
		c := controllers.NewMembersController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/members", nil)
		rr := httptest.NewRecorder()

		c.ListMembers(rr, req, "group-1")

		require.Equal(t, http.StatusOK, rr.Code)
		var got []api.Member
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Len(t, got, 2)
		require.Equal(t, "member-1", got[0].Id)
		require.Equal(t, "member-2", got[1].Id)
	})

	t.Run("ListMembers_ShouldReturn200WithEmptyArray_WhenGroupHasNoMembers", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().List(mock.Anything, "group-1").Return([]domain.Member{}, nil).Once()
		c := controllers.NewMembersController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/members", nil)
		rr := httptest.NewRecorder()

		c.ListMembers(rr, req, "group-1")

		require.Equal(t, http.StatusOK, rr.Code)
		require.JSONEq(t, "[]", rr.Body.String())
	})

	t.Run("ListMembers_ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().List(mock.Anything, "missing").Return(nil, member.ErrGroupNotFound).Once()
		c := controllers.NewMembersController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/missing/members", nil)
		rr := httptest.NewRecorder()

		c.ListMembers(rr, req, "missing")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})

	t.Run("ListMembers_ShouldReturn500_WhenServiceFailsUnexpectedly", func(t *testing.T) {
		svc := mocks.NewMockMembersService(t)
		svc.EXPECT().List(mock.Anything, "group-1").Return(nil, errors.New("boom")).Once()
		c := controllers.NewMembersController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1/members", nil)
		rr := httptest.NewRecorder()

		c.ListMembers(rr, req, "group-1")

		require.Equal(t, http.StatusInternalServerError, rr.Code)
	})
}
