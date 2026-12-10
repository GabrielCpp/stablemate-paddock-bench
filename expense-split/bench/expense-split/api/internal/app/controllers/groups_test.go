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
	"example.com/expense-split/api/internal/core/services/group"
	"example.com/expense-split/api/pkg/api"
)

func Test_GroupsController_ShouldHandleCreateAndGetScenarios(t *testing.T) {
	sampleGroup := &domain.Group{
		ID:        "group-1",
		Name:      "Trip to Japan",
		CreatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
		UpdatedAt: time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC),
	}

	t.Run("CreateGroup_ShouldReturn201WithGroup_WhenNameIsValid", func(t *testing.T) {
		svc := mocks.NewMockGroupsService(t)
		svc.EXPECT().Create(mock.Anything, "Trip to Japan").Return(sampleGroup, nil).Once()
		c := controllers.NewGroupsController(svc)

		body, err := json.Marshal(api.CreateGroupRequest{Name: "Trip to Japan"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateGroup(rr, req)

		require.Equal(t, http.StatusCreated, rr.Code)
		var got api.Group
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Equal(t, "group-1", got.Id)
		require.Equal(t, "Trip to Japan", got.Name)
	})

	t.Run("CreateGroup_ShouldReturn400_WhenNameIsEmpty", func(t *testing.T) {
		svc := mocks.NewMockGroupsService(t)
		svc.EXPECT().Create(mock.Anything, "").Return(nil, group.ErrValidation).Once()
		c := controllers.NewGroupsController(svc)

		body, err := json.Marshal(api.CreateGroupRequest{Name: ""})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateGroup(rr, req)

		require.Equal(t, http.StatusBadRequest, rr.Code)
	})

	t.Run("CreateGroup_ShouldReturn500_WhenServiceFailsUnexpectedly", func(t *testing.T) {
		svc := mocks.NewMockGroupsService(t)
		svc.EXPECT().Create(mock.Anything, "Trip to Japan").Return(nil, errors.New("boom")).Once()
		c := controllers.NewGroupsController(svc)

		body, err := json.Marshal(api.CreateGroupRequest{Name: "Trip to Japan"})
		require.NoError(t, err)

		req := httptest.NewRequest(http.MethodPost, "/groups", bytes.NewReader(body))
		rr := httptest.NewRecorder()

		c.CreateGroup(rr, req)

		require.Equal(t, http.StatusInternalServerError, rr.Code)
	})

	t.Run("GetGroup_ShouldReturn200WithGroup_WhenFound", func(t *testing.T) {
		svc := mocks.NewMockGroupsService(t)
		svc.EXPECT().Get(mock.Anything, "group-1").Return(sampleGroup, nil).Once()
		c := controllers.NewGroupsController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/group-1", nil)
		rr := httptest.NewRecorder()

		c.GetGroup(rr, req, "group-1")

		require.Equal(t, http.StatusOK, rr.Code)
		var got api.Group
		require.NoError(t, json.Unmarshal(rr.Body.Bytes(), &got))
		require.Equal(t, "group-1", got.Id)
	})

	t.Run("GetGroup_ShouldReturn404_WhenGroupDoesNotExist", func(t *testing.T) {
		svc := mocks.NewMockGroupsService(t)
		svc.EXPECT().Get(mock.Anything, "missing").Return(nil, group.ErrNotFound).Once()
		c := controllers.NewGroupsController(svc)

		req := httptest.NewRequest(http.MethodGet, "/groups/missing", nil)
		rr := httptest.NewRecorder()

		c.GetGroup(rr, req, "missing")

		require.Equal(t, http.StatusNotFound, rr.Code)
	})
}
