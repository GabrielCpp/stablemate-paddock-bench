package diff

import (
	"example.com/zeta/internal/changes"
	"example.com/zeta/internal/store"
)

var ignoredFields = map[string]bool{
	"sla":         true,
	"resolved_at": true,
}

func Ignored(field string) bool {
	return store.IsKeyField(field) || ignoredFields[field]
}

func Changes(oldImage, newImage map[string]any) []changes.Change {
	return changes.Diff(oldImage, newImage, Ignored)
}

func Snapshot(image map[string]any) map[string]any {
	out := make(map[string]any, len(image))
	for name, value := range image {
		if !store.IsKeyField(name) {
			out[name] = value
		}
	}
	return out
}

func Text(image map[string]any, field string) string {
	value, _ := image[field].(string)
	return value
}

func Actor(oldImage, newImage map[string]any) string {
	if actor := Text(newImage, store.AttrLastActor); actor != "" {
		return actor
	}
	return Text(oldImage, store.AttrLastActor)
}
