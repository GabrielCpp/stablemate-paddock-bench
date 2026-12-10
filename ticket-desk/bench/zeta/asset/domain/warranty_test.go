package domain

import (
	"testing"
	"time"

	"github.com/stretchr/testify/require"
)

func TestParseWindow(t *testing.T) {
	d, err := ParseWindow("30d")
	require.NoError(t, err)
	require.Equal(t, 30*24*time.Hour, d)
	d, err = ParseWindow("36h")
	require.NoError(t, err)
	require.Equal(t, 36*time.Hour, d)
	_, err = ParseWindow("soon")
	require.Error(t, err)
	_, err = ParseWindow("-3d")
	require.Error(t, err)
}

func TestWarrantyExpiring(t *testing.T) {
	now := time.Date(2026, 3, 1, 0, 0, 0, 0, time.UTC)
	at := func(days int) *time.Time {
		v := now.AddDate(0, 0, days)
		return &v
	}
	assets := []Asset{
		{ID: "AS-1", WarrantyEnd: at(20)},
		{ID: "AS-2", WarrantyEnd: at(5)},
		{ID: "AS-3", WarrantyEnd: at(45)},
		{ID: "AS-4", WarrantyEnd: at(-2)},
		{ID: "AS-5"},
	}
	got := WarrantyExpiring(assets, now, 30*24*time.Hour)
	require.Len(t, got, 2)
	require.Equal(t, "AS-2", got[0].ID)
	require.Equal(t, "AS-1", got[1].ID)
}
