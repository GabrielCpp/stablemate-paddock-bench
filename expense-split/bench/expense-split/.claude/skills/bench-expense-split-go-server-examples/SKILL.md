---
name: bench-expense-split-go-server-examples
description: "Level 3: Go Server Examples. Applies to api/internal/app/server.go."
metadata:
  generated_by: farrier
  source: library/skills/stacks/go/go-server-examples/SKILL.md
  resolve: "farrier source .claude/skills/bench-expense-split-go-server-examples/SKILL.md"
  do_not_edit: "generated — run the `resolve` command below for this machine's editable source path, edit that, then `make agent-install` to regenerate"
---

# Level 3: Go Server Examples

Use these examples only when adding or reviewing server delegation methods.

## Server Example: Route Delegation

`internal/app/server.go`:

```go
package app

import (
    "net/http"

    "github.com/yourorg/project/internal/app/controllers"
    "github.com/yourorg/project/pkg/api"
)

type Server struct {
    api.Unimplemented
    profile *controllers.ProfileController
}

func NewServer(profileCtrl *controllers.ProfileController) *Server {
    return &Server{
        profile: profileCtrl,
    }
}

// Explicit delegation (required because of Unimplemented)
func (s *Server) GetProfile(w http.ResponseWriter, r *http.Request) {
    s.profile.GetProfile(w, r)
}

func (s *Server) UpdateProfile(w http.ResponseWriter, r *http.Request) {
    s.profile.UpdateProfile(w, r)
}
```

---
