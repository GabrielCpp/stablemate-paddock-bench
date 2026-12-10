package ids

import "github.com/google/uuid"

type Generator interface {
	NewID() string
}

type UUIDv7 struct{}

func (UUIDv7) NewID() string {
	return uuid.Must(uuid.NewV7()).String()
}
