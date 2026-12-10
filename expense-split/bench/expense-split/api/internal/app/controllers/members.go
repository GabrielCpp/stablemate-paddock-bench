package controllers

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"

	"example.com/expense-split/api/internal/app/exceptions"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/member"
	"example.com/expense-split/api/pkg/api"
)

// MembersService is the narrow interface MembersController needs from the member business
// logic. Declared here (the consumer) rather than depending on the concrete *member.Service type.
type MembersService interface {
	Add(ctx context.Context, groupID, name string) (*domain.Member, error)
	List(ctx context.Context, groupID string) ([]domain.Member, error)
}

// MembersController is the thin HTTP adapter for the /groups/{groupId}/members endpoints.
type MembersController struct {
	service MembersService
}

// NewMembersController builds a MembersController.
func NewMembersController(service MembersService) *MembersController {
	return &MembersController{service: service}
}

// AddMember handles POST /groups/{groupId}/members.
func (c *MembersController) AddMember(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.addMember(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *MembersController) addMember(w http.ResponseWriter, r *http.Request, groupID string) error {
	var req api.AddMemberRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		return exceptions.BadRequest("invalid JSON body")
	}

	m, err := c.service.Add(r.Context(), groupID, req.Name)
	if err != nil {
		if errors.Is(err, member.ErrValidation) {
			return exceptions.ValidationError("invalid member", map[string]string{
				"name": "must not be empty or whitespace-only",
			})
		}
		if errors.Is(err, member.ErrGroupNotFound) {
			return exceptions.NotFound("group")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusCreated, domainToAPIMember(m))
}

// ListMembers handles GET /groups/{groupId}/members.
func (c *MembersController) ListMembers(w http.ResponseWriter, r *http.Request, groupID string) {
	if err := c.listMembers(w, r, groupID); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *MembersController) listMembers(w http.ResponseWriter, r *http.Request, groupID string) error {
	members, err := c.service.List(r.Context(), groupID)
	if err != nil {
		if errors.Is(err, member.ErrValidation) {
			return exceptions.ValidationError("invalid group", map[string]string{
				"groupId": "must not be empty",
			})
		}
		if errors.Is(err, member.ErrGroupNotFound) {
			return exceptions.NotFound("group")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusOK, domainToAPIMembers(members))
}

func domainToAPIMembers(members []domain.Member) []api.Member {
	resp := make([]api.Member, 0, len(members))
	for i := range members {
		resp = append(resp, domainToAPIMember(&members[i]))
	}
	return resp
}

func domainToAPIMember(m *domain.Member) api.Member {
	resp := api.Member{
		Id:      m.ID,
		GroupId: m.GroupID,
		Name:    m.Name,
	}
	if !m.CreatedAt.IsZero() {
		resp.CreatedAt = &m.CreatedAt
	}
	if !m.UpdatedAt.IsZero() {
		resp.UpdatedAt = &m.UpdatedAt
	}
	return resp
}
