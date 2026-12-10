package app

import (
	"context"
	"time"

	"example.com/zeta/asset/domain"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/seeddata"
)

const seedActor = "seed"

func (c *Container) Seed(ctx context.Context) (int, error) {
	samples := seeddata.Assets()
	if len(samples) == 0 {
		return 0, nil
	}
	taken, err := c.Store.TagTaken(ctx, samples[0].Tag)
	if err != nil || taken {
		return 0, err
	}
	now := time.Now().UTC()
	created := 0
	for _, s := range samples {
		id, err := c.Store.NextID(ctx)
		if err != nil {
			return created, err
		}
		if id != seeddata.AssetID(s.Tag) {
			return created, apperr.Conflict("asset counter is at %s, expected %s", id, seeddata.AssetID(s.Tag))
		}
		bought := now.Add(-s.Bought)
		warranty := now.Add(-s.Warranty)
		asset := domain.Asset{
			ID:           id,
			Tag:          s.Tag,
			Kind:         domain.Kind(s.Kind),
			Model:        s.Model,
			Serial:       s.Serial,
			Status:       domain.Status(s.Status),
			HolderID:     s.Holder,
			Location:     s.Location,
			PurchaseDate: &bought,
			WarrantyEnd:  &warranty,
			Notes:        s.Notes,
			Version:      1,
			LastActor:    seedActor,
			CreatedAt:    bought,
			UpdatedAt:    now,
		}
		if err := c.Store.Create(ctx, asset); err != nil {
			return created, err
		}
		created++
	}
	return created, nil
}
