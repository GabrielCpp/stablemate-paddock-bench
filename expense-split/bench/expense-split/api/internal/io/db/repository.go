package db

import (
	"context"
	"errors"

	"cloud.google.com/go/firestore"
	"github.com/google/uuid"
	"google.golang.org/api/iterator"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/status"
)

// ErrNotFound is returned by Repository methods when the requested document does not exist.
var ErrNotFound = errors.New("document not found")

// ToDomain converts a Firestore entity into its domain representation.
type ToDomain[T any, E any] func(id string, src *E) (T, error)

// ToEntity converts a domain value into its Firestore entity representation, returning the
// document ID to use.
type ToEntity[T any, E any] func(obj T) (id string, entity *E, err error)

// Repository is a generic Firestore-backed CRUD engine bound to a single collection via
// domain<->entity mapping functions supplied by a named constructor (see group_repository.go).
type Repository[T any, E any] struct {
	client     *firestore.Client
	collection string
	toDomain   ToDomain[T, E]
	toEntity   ToEntity[T, E]
}

// NewRepository builds a generic Repository bound to the given collection.
func NewRepository[T any, E any](client *firestore.Client, collection string, toDomain ToDomain[T, E], toEntity ToEntity[T, E]) *Repository[T, E] {
	return &Repository[T, E]{
		client:     client,
		collection: collection,
		toDomain:   toDomain,
		toEntity:   toEntity,
	}
}

// Get fetches a document by ID. Returns ErrNotFound if the document does not exist. Every
// document is stored under a UUID, so any other id names none. Firestore would answer some of
// those, such as one with a slash, with an error instead.
func (r *Repository[T, E]) Get(ctx context.Context, id string) (*T, error) {
	if uuid.Validate(id) != nil {
		return nil, ErrNotFound
	}

	snap, err := r.client.Collection(r.collection).Doc(id).Get(ctx)
	if err != nil {
		if status.Code(err) == codes.NotFound {
			return nil, ErrNotFound
		}
		return nil, err
	}

	var entity E
	if err := snap.DataTo(&entity); err != nil {
		return nil, err
	}

	obj, err := r.toDomain(snap.Ref.ID, &entity)
	if err != nil {
		return nil, err
	}

	return &obj, nil
}

// Set creates or overwrites the document for obj.
func (r *Repository[T, E]) Set(ctx context.Context, obj T) error {
	id, entity, err := r.toEntity(obj)
	if err != nil {
		return err
	}

	_, err = r.client.Collection(r.collection).Doc(id).Set(ctx, entity)
	return err
}

// List runs queryFn against the bound collection and returns every matching document mapped to
// its domain representation. An empty result set returns an empty, non-nil slice and no error.
func (r *Repository[T, E]) List(ctx context.Context, queryFn func(*firestore.CollectionRef) firestore.Query) ([]T, error) {
	query := queryFn(r.client.Collection(r.collection))

	iter := query.Documents(ctx)
	defer iter.Stop()

	results := make([]T, 0)
	for {
		snap, err := iter.Next()
		if errors.Is(err, iterator.Done) {
			break
		}
		if err != nil {
			return nil, err
		}

		var entity E
		if err := snap.DataTo(&entity); err != nil {
			return nil, err
		}

		obj, err := r.toDomain(snap.Ref.ID, &entity)
		if err != nil {
			return nil, err
		}

		results = append(results, obj)
	}

	return results, nil
}

// byGroup selects the documents of a collection that belong to groupID.
func byGroup(groupID string) func(*firestore.CollectionRef) firestore.Query {
	return func(col *firestore.CollectionRef) firestore.Query {
		return col.Where("group_id", "==", groupID)
	}
}
