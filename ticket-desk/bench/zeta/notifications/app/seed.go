package app

import (
	"context"
	"time"

	"example.com/zeta/internal/seeddata"
	"example.com/zeta/notifications/domain"
)

const (
	seedPlatform   = "android"
	seedAppVersion = "1.0.0"
)

func (c *Container) Seed(ctx context.Context) error {
	device := domain.NewDevice(seeddata.Casey, seedPlatform, seeddata.CaseyPushToken, seedAppVersion, time.Now())
	device.LastActor = "seed"
	return c.Store.PutDevice(ctx, device)
}
