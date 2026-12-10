package pagination

import (
	"encoding/base64"
	"strconv"
	"strings"

	"example.com/zeta/internal/apperr"
)

const (
	DefaultSize = 25
	MaxSize     = 100
)

func Size(requested int32) int {
	switch {
	case requested <= 0:
		return DefaultSize
	case requested > MaxSize:
		return MaxSize
	}
	return int(requested)
}

func Offset(token string) (int, error) {
	if token == "" {
		return 0, nil
	}
	raw, err := base64.RawURLEncoding.DecodeString(token)
	if err != nil || !strings.HasPrefix(string(raw), "o:") {
		return 0, apperr.Invalid("invalid page token")
	}
	n, err := strconv.Atoi(strings.TrimPrefix(string(raw), "o:"))
	if err != nil || n < 0 {
		return 0, apperr.Invalid("invalid page token")
	}
	return n, nil
}

func Page[T any](items []T, size int32, token string) ([]T, string, error) {
	offset, err := Offset(token)
	if err != nil {
		return nil, "", err
	}
	limit := Size(size)
	if offset >= len(items) {
		return nil, "", nil
	}
	end := offset + limit
	if end >= len(items) {
		return items[offset:], "", nil
	}
	return items[offset:end], base64.RawURLEncoding.EncodeToString([]byte("o:" + strconv.Itoa(end))), nil
}
