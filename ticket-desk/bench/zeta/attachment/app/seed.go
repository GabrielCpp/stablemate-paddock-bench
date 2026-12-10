package app

import (
	"context"
	"time"

	"example.com/zeta/attachment/domain"
	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/seeddata"
)

const seedActor = "seed"

func (c *Container) Seed(ctx context.Context) (int, error) {
	samples := seeddata.StoredAttachments()
	now := time.Now().UTC()
	created := 0
	for i, s := range samples {
		want := seeddata.AttachmentID(i)
		exists, err := c.Store.Exists(ctx, want)
		if err != nil {
			return created, err
		}
		if exists {
			continue
		}
		id, err := c.Store.NextID(ctx)
		if err != nil {
			return created, err
		}
		if id != want {
			return created, apperr.Conflict("attachment counter is at %s, expected %s", id, want)
		}
		ownerID := seeddata.TicketID(s.Ticket - 1)
		key := domain.ObjectKey(domain.OwnerTicket, ownerID, id, s.FileName)
		if err := c.Objects.Put(ctx, key, s.ContentType, []byte(s.Content)); err != nil {
			return created, err
		}
		at := now.Add(-time.Duration(len(samples)-i) * time.Hour)
		a := domain.Attachment{
			ID:          id,
			OwnerKind:   domain.OwnerTicket,
			OwnerID:     ownerID,
			FileName:    s.FileName,
			ContentType: s.ContentType,
			Size:        int64(len(s.Content)),
			S3Key:       key,
			ScanStatus:  domain.ScanStatus(s.Scan),
			UploaderID:  s.Uploader,
			Uploaded:    true,
			ScannedAt:   &at,
			Version:     1,
			LastActor:   seedActor,
			CreatedAt:   at,
			UpdatedAt:   at,
		}
		if err := c.Store.Create(ctx, a); err != nil {
			return created, err
		}
		created++
	}
	return created, nil
}
