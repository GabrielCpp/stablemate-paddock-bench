package app

import (
	"net/http"

	"example.com/expense-split/api/internal/app/controllers"
	"example.com/expense-split/api/pkg/api"
)

// Server implements the generated api.ServerInterface by delegating to feature controllers.
type Server struct {
	api.Unimplemented
	groups     *controllers.GroupsController
	members    *controllers.MembersController
	expenses   *controllers.ExpensesController
	settlement *controllers.SettlementController
}

// NewServer builds the composite Server from its feature controllers.
func NewServer(groups *controllers.GroupsController, members *controllers.MembersController, expenses *controllers.ExpensesController, settlement *controllers.SettlementController) *Server {
	return &Server{groups: groups, members: members, expenses: expenses, settlement: settlement}
}

// CreateGroup delegates to the groups controller.
func (s *Server) CreateGroup(w http.ResponseWriter, r *http.Request) {
	s.groups.CreateGroup(w, r)
}

// GetGroup delegates to the groups controller.
func (s *Server) GetGroup(w http.ResponseWriter, r *http.Request, id string) {
	s.groups.GetGroup(w, r, id)
}

// AddMember delegates to the members controller.
func (s *Server) AddMember(w http.ResponseWriter, r *http.Request, groupId string) {
	s.members.AddMember(w, r, groupId)
}

// ListMembers delegates to the members controller.
func (s *Server) ListMembers(w http.ResponseWriter, r *http.Request, groupId string) {
	s.members.ListMembers(w, r, groupId)
}

// CreateExpense delegates to the expenses controller.
func (s *Server) CreateExpense(w http.ResponseWriter, r *http.Request, groupId string) {
	s.expenses.CreateExpense(w, r, groupId)
}

// ListExpenses delegates to the expenses controller.
func (s *Server) ListExpenses(w http.ResponseWriter, r *http.Request, groupId string) {
	s.expenses.ListExpenses(w, r, groupId)
}

// GetSettlement delegates to the settlement controller.
func (s *Server) GetSettlement(w http.ResponseWriter, r *http.Request, groupId string) {
	s.settlement.GetSettlement(w, r, groupId)
}

var _ api.ServerInterface = (*Server)(nil)
