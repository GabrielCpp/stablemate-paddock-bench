---
name: bench-expense-split-go-domain-examples
description: "Level 3: Go Domain Examples. Applies to api/internal/core/domain/**/*.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-domain-examples/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-domain-examples/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Level 3: Go Domain Examples

Use these examples only when adding or reviewing domain model shapes.

## Domain Example: Profile Model

`internal/core/domain/models.go`:

```go
package domain

import "time"

type Profile struct {
    ID          string
    UserID      string
    DisplayName string
    Bio         string
    Age         int
    CreatedAt   time.Time
    UpdatedAt   time.Time
}
```

---
