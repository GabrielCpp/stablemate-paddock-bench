package db

import (
	"cloud.google.com/go/firestore"

	"example.com/expense-split/api/internal/core/domain"
)

// groupsCollection is the Firestore collection groups are stored in.
const groupsCollection = "groups"

// NewGroupRepository builds the Firestore-backed repository for domain.Group, bound to the
// "groups" collection.
func NewGroupRepository(client *firestore.Client) *Repository[domain.Group, GroupEntity] {
	return NewRepository[domain.Group, GroupEntity](client, groupsCollection, GroupToDomain, GroupToEntity)
}

func inGroup(groupID string) func(*firestore.CollectionRef) firestore.Query {
	return func(col *firestore.CollectionRef) firestore.Query {
		return col.Where("group_id", "==", groupID)
	}
}
