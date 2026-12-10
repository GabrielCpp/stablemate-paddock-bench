package app

import (
	"context"
	"strconv"
	"time"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/seeddata"
	"example.com/zeta/knowledge/domain"
)

const seedActor = "seed"

func (c *Container) Seed(ctx context.Context) (int, error) {
	exists, err := c.Store.Exists(ctx, "KB-1")
	if err != nil || exists {
		return 0, err
	}
	samples := seeddata.Articles()
	now := time.Now().UTC()
	for i, s := range samples {
		id, err := c.Store.NextID(ctx)
		if err != nil {
			return i, err
		}
		if want := "KB-" + strconv.Itoa(i+1); id != want {
			return i, apperr.Conflict("article counter is at %s, expected %s", id, want)
		}
		at := now.Add(-time.Duration(len(samples)-i) * 24 * time.Hour)
		article := domain.Article{
			ID:        id,
			Title:     s.Title,
			Body:      s.Body,
			Category:  s.Category,
			Tags:      s.Tags,
			Status:    domain.Status(s.Status),
			AuthorID:  s.Author,
			Helpful:   s.Helpful,
			Unhelpful: s.Unhelp,
			Version:   1,
			LastActor: seedActor,
			CreatedAt: at,
			UpdatedAt: at,
		}
		if err := c.Store.Create(ctx, article); err != nil {
			return i, err
		}
	}
	return len(samples), nil
}
