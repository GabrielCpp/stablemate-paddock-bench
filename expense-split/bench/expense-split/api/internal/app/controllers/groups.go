package controllers

import (
	"context"
	"encoding/json"
	"errors"
	"net/http"

	"example.com/expense-split/api/internal/app/exceptions"
	"example.com/expense-split/api/internal/core/domain"
	"example.com/expense-split/api/internal/core/services/group"
	"example.com/expense-split/api/pkg/api"
)

// GroupsService is the narrow interface GroupsController needs from the group business logic.
// Declared here (the consumer) rather than depending on the concrete *group.Service type.
type GroupsService interface {
	Create(ctx context.Context, name string) (*domain.Group, error)
	Get(ctx context.Context, id string) (*domain.Group, error)
}

// GroupsController is the thin HTTP adapter for the /groups endpoints.
type GroupsController struct {
	service GroupsService
}

// NewGroupsController builds a GroupsController.
func NewGroupsController(service GroupsService) *GroupsController {
	return &GroupsController{service: service}
}

// CreateGroup handles POST /groups.
func (c *GroupsController) CreateGroup(w http.ResponseWriter, r *http.Request) {
	if err := c.createGroup(w, r); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *GroupsController) createGroup(w http.ResponseWriter, r *http.Request) error {
	var req api.CreateGroupRequest
	if err := json.NewDecoder(r.Body).Decode(&req); err != nil {
		return exceptions.BadRequest("invalid JSON body")
	}

	g, err := c.service.Create(r.Context(), req.Name)
	if err != nil {
		if errors.Is(err, group.ErrValidation) {
			return exceptions.ValidationError("invalid group name", map[string]string{
				"name": "must not be empty or whitespace-only",
			})
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusCreated, domainToAPIGroup(g))
}

// GetGroup handles GET /groups/{id}.
func (c *GroupsController) GetGroup(w http.ResponseWriter, r *http.Request, id string) {
	if err := c.getGroup(w, r, id); err != nil {
		exceptions.WriteError(w, err)
	}
}

func (c *GroupsController) getGroup(w http.ResponseWriter, r *http.Request, id string) error {
	if id == "" {
		return exceptions.BadRequest("id is required")
	}

	g, err := c.service.Get(r.Context(), id)
	if err != nil {
		if errors.Is(err, group.ErrNotFound) {
			return exceptions.NotFound("group")
		}
		if errors.Is(err, group.ErrValidation) {
			return exceptions.BadRequest("invalid group id")
		}
		return exceptions.ErrInternal.Wrap(err)
	}

	return writeJSON(w, http.StatusOK, domainToAPIGroup(g))
}

func domainToAPIGroup(g *domain.Group) api.Group {
	resp := api.Group{
		Id:   g.ID,
		Name: g.Name,
	}
	if !g.CreatedAt.IsZero() {
		resp.CreatedAt = &g.CreatedAt
	}
	if !g.UpdatedAt.IsZero() {
		resp.UpdatedAt = &g.UpdatedAt
	}
	return resp
}

func writeJSON(w http.ResponseWriter, status int, body any) error {
	w.Header().Set("Content-Type", "application/json")
	w.WriteHeader(status)
	return json.NewEncoder(w).Encode(body)
}
