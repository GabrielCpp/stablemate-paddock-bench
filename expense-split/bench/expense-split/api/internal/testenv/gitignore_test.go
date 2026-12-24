package testenv_test

import (
	"os"
	"os/exec"
	"testing"

	"github.com/stretchr/testify/assert"
)

func TestRepository_ShouldIgnoreTheMachineLocalAgentFiles(t *testing.T) {
	paths := []string{
		".agents/runs/x",
		".agents/operator/x",
		".agents/skills/x/SKILL.md",
		".agents/prompts/x.md",
		".agents/workflows/x.yaml",
		".agents/local.compose.yaml",
		".agents/agents-context.json",
		".agents/agents-context.x.json",
	}
	for _, path := range paths {
		t.Run(path, func(t *testing.T) {
			cmd := exec.Command("git", "-c", "core.excludesFile="+os.DevNull, "check-ignore", "--quiet", "--no-index", path)
			cmd.Dir = "../../.."

			assert.NoError(t, cmd.Run(), "git does not ignore %s", path)
		})
	}
}
