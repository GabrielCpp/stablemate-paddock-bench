package app

import (
	"context"
	"fmt"

	"cloud.google.com/go/firestore"
	"go.uber.org/zap"

	"example.com/expense-split/api/internal/app/controllers"
	"example.com/expense-split/api/internal/app/exceptions"
	"example.com/expense-split/api/internal/core/services/expense"
	"example.com/expense-split/api/internal/core/services/group"
	"example.com/expense-split/api/internal/core/services/member"
	"example.com/expense-split/api/internal/core/services/settlement"
	"example.com/expense-split/api/internal/io/db"
)

// Container holds every constructed dependency for the service. Only controllers (and the
// composed Server) are exported; repositories and services are local to NewContainer.
type Container struct {
	Settings  *Settings
	Logger    *zap.Logger
	Firestore *firestore.Client

	GroupsController      *controllers.GroupsController
	MembersController     *controllers.MembersController
	ExpensesController    *controllers.ExpensesController
	SettlementsController *controllers.SettlementsController

	Server *Server
}

// NewContainer wires every dependency for the service: infrastructure -> repository -> service
// -> controller -> server.
func NewContainer(ctx context.Context, settings *Settings) (*Container, error) {
	logger, err := newLogger(settings)
	if err != nil {
		return nil, fmt.Errorf("build logger: %w", err)
	}
	exceptions.SetLogger(logger)

	projectID := settings.FirebaseProjectID
	if projectID == "" {
		projectID = "expense-split-local"
	}

	fsClient, err := firestore.NewClient(ctx, projectID)
	if err != nil {
		return nil, fmt.Errorf("build firestore client: %w", err)
	}

	// Groups feature
	groupRepo := db.NewGroupRepository(fsClient)
	groupService := group.NewService(groupRepo, logger)
	groupsController := controllers.NewGroupsController(groupService)

	// Members feature
	memberRepo := db.NewMemberRepository(fsClient)
	memberService := member.NewService(memberRepo, groupRepo, logger)
	membersController := controllers.NewMembersController(memberService)

	// Expenses feature
	expenseRepo := db.NewExpenseRepository(fsClient)
	expenseService := expense.NewService(expenseRepo, groupRepo, memberService, logger)
	expensesController := controllers.NewExpensesController(expenseService)

	// Settlement feature
	settlementService := settlement.NewService(groupRepo, memberRepo, expenseRepo, logger)
	settlementsController := controllers.NewSettlementsController(settlementService)

	server := NewServer(groupsController, membersController, expensesController, settlementsController)

	return &Container{
		Settings:              settings,
		Logger:                logger,
		Firestore:             fsClient,
		GroupsController:      groupsController,
		MembersController:     membersController,
		ExpensesController:    expensesController,
		SettlementsController: settlementsController,
		Server:                server,
	}, nil
}

// Close releases resources held by the container.
func (c *Container) Close() error {
	_ = c.Logger.Sync()
	if c.Firestore != nil {
		return c.Firestore.Close()
	}
	return nil
}

func newLogger(settings *Settings) (*zap.Logger, error) {
	if settings.Stage == "local" {
		return zap.NewDevelopment()
	}
	return zap.NewProduction()
}
