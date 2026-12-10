package domain

import (
	"fmt"
	"sort"
	"strconv"
	"strings"
	"time"
)

func ParseWindow(raw string) (time.Duration, error) {
	if days, ok := strings.CutSuffix(raw, "d"); ok {
		n, err := strconv.Atoi(days)
		if err != nil || n < 0 {
			return 0, fmt.Errorf("invalid window %q", raw)
		}
		return time.Duration(n) * 24 * time.Hour, nil
	}
	d, err := time.ParseDuration(raw)
	if err != nil || d < 0 {
		return 0, fmt.Errorf("invalid window %q", raw)
	}
	return d, nil
}

func WarrantyExpiring(assets []Asset, now time.Time, within time.Duration) []Asset {
	limit := now.Add(within)
	var out []Asset
	for _, a := range assets {
		if a.WarrantyEnd == nil || a.WarrantyEnd.Before(now) || a.WarrantyEnd.After(limit) {
			continue
		}
		out = append(out, a)
	}
	sort.Slice(out, func(i, j int) bool { return out[i].WarrantyEnd.Before(*out[j].WarrantyEnd) })
	return out
}
