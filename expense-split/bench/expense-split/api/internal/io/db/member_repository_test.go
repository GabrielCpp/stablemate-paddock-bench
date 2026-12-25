package db

import (
	"testing"
	"time"

	"github.com/stretchr/testify/require"

	"example.com/expense-split/api/internal/core/domain"
)

func Test_sortByJoinOrder_ShouldOrderByCreationThenID(t *testing.T) {
	first := time.Date(2024, 1, 1, 0, 0, 0, 0, time.UTC)
	second := first.Add(time.Microsecond)

	members := []domain.Member{
		{ID: "a", CreatedAt: second},
		{ID: "z", CreatedAt: first},
		{ID: "m", CreatedAt: first},
	}
	sortByJoinOrder(members)

	ids := make([]string, 0, len(members))
	for _, m := range members {
		ids = append(ids, m.ID)
	}
	require.Equal(t, []string{"m", "z", "a"}, ids)
}
