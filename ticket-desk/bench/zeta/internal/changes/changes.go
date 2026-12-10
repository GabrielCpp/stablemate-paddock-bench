package changes

import (
	"fmt"
	"sort"
	"strconv"
	"strings"
)

type Change struct {
	Field string `json:"field"`
	From  string `json:"from"`
	To    string `json:"to"`
}

func Diff(oldFields, newFields map[string]any, ignore func(field string) bool) []Change {
	names := map[string]struct{}{}
	for name := range oldFields {
		names[name] = struct{}{}
	}
	for name := range newFields {
		names[name] = struct{}{}
	}
	sorted := make([]string, 0, len(names))
	for name := range names {
		if ignore != nil && ignore(name) {
			continue
		}
		sorted = append(sorted, name)
	}
	sort.Strings(sorted)
	var out []Change
	for _, name := range sorted {
		from, to := Text(oldFields[name]), Text(newFields[name])
		if from != to {
			out = append(out, Change{Field: name, From: from, To: to})
		}
	}
	return out
}

func Text(value any) string {
	switch v := value.(type) {
	case nil:
		return ""
	case string:
		return v
	case bool:
		return strconv.FormatBool(v)
	case float64:
		return strconv.FormatFloat(v, 'f', -1, 64)
	case int:
		return strconv.Itoa(v)
	case []string:
		sorted := append([]string(nil), v...)
		sort.Strings(sorted)
		return strings.Join(sorted, ",")
	case []any:
		parts := make([]string, 0, len(v))
		for _, item := range v {
			parts = append(parts, Text(item))
		}
		sort.Strings(parts)
		return strings.Join(parts, ",")
	}
	return fmt.Sprint(value)
}

func Lookup(list []Change, field string) (Change, bool) {
	for _, c := range list {
		if c.Field == field {
			return c, true
		}
	}
	return Change{}, false
}
