package db

import "example.com/expense-split/api/internal/core/domain"

// GroupToDomain converts a GroupEntity read from Firestore into a domain.Group.
func GroupToDomain(id string, entity *GroupEntity) (domain.Group, error) {
	return domain.Group{
		ID:        id,
		Name:      entity.Name,
		CreatedAt: entity.CreatedAt,
		UpdatedAt: entity.UpdatedAt,
	}, nil
}

// GroupToEntity converts a domain.Group into its Firestore entity representation.
func GroupToEntity(group domain.Group) (string, *GroupEntity, error) {
	return group.ID, &GroupEntity{
		Name:      group.Name,
		CreatedAt: group.CreatedAt,
		UpdatedAt: group.UpdatedAt,
	}, nil
}

// MemberToDomain converts a MemberEntity read from Firestore into a domain.Member.
func MemberToDomain(id string, entity *MemberEntity) (domain.Member, error) {
	return domain.Member{
		ID:        id,
		GroupID:   entity.GroupID,
		Name:      entity.Name,
		CreatedAt: entity.CreatedAt,
		UpdatedAt: entity.UpdatedAt,
	}, nil
}

// MemberToEntity converts a domain.Member into its Firestore entity representation.
func MemberToEntity(member domain.Member) (string, *MemberEntity, error) {
	return member.ID, &MemberEntity{
		GroupID:   member.GroupID,
		Name:      member.Name,
		CreatedAt: member.CreatedAt,
		UpdatedAt: member.UpdatedAt,
	}, nil
}

// ExpenseToDomain converts an ExpenseEntity read from Firestore into a domain.Expense.
func ExpenseToDomain(id string, entity *ExpenseEntity) (domain.Expense, error) {
	return domain.Expense{
		ID:          id,
		GroupID:     entity.GroupID,
		PayerID:     entity.PayerID,
		AmountCents: entity.AmountCents,
		Description: entity.Description,
		CreatedAt:   entity.CreatedAt,
		UpdatedAt:   entity.UpdatedAt,
	}, nil
}

// ExpenseToEntity converts a domain.Expense into its Firestore entity representation.
func ExpenseToEntity(expense domain.Expense) (string, *ExpenseEntity, error) {
	return expense.ID, &ExpenseEntity{
		GroupID:     expense.GroupID,
		PayerID:     expense.PayerID,
		AmountCents: expense.AmountCents,
		Description: expense.Description,
		CreatedAt:   expense.CreatedAt,
		UpdatedAt:   expense.UpdatedAt,
	}, nil
}
