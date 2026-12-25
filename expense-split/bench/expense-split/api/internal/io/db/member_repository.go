package db

import (
	"cmp"
	"context"
	"slices"
	"strings"

	"cloud.google.com/go/firestore"

	"example.com/expense-split/api/internal/core/domain"
)

// membersCollection is the Firestore collection members are stored in.
const membersCollection = "members"

// MemberRepository is the Firestore-backed repository for domain.Member, with member-specific
// query helpers layered on top of the generic Repository.
type MemberRepository struct {
	*Repository[domain.Member, MemberEntity]
}

// NewMemberRepository builds the Firestore-backed repository for domain.Member, bound to the
// "members" collection.
func NewMemberRepository(client *firestore.Client) *MemberRepository {
	return &MemberRepository{
		Repository: NewRepository[domain.Member, MemberEntity](client, membersCollection, MemberToDomain, MemberToEntity),
	}
}

// ListByGroup returns every member belonging to groupID, in the order they joined.
func (r *MemberRepository) ListByGroup(ctx context.Context, groupID string) ([]domain.Member, error) {
	members, err := r.List(ctx, func(col *firestore.CollectionRef) firestore.Query {
		return col.Where("group_id", "==", groupID)
	})
	if err != nil {
		return nil, err
	}

	sortByJoinOrder(members)
	return members, nil
}

// sortByJoinOrder sorts members by creation time, then by id so that members created at the same
// instant still have one stable order. It runs here because an OrderBy next to the group_id
// filter would need a composite index.
func sortByJoinOrder(members []domain.Member) {
	slices.SortFunc(members, func(a, b domain.Member) int {
		return cmp.Or(a.CreatedAt.Compare(b.CreatedAt), strings.Compare(a.ID, b.ID))
	})
}
