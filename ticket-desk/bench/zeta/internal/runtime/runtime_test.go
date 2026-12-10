package runtime

import (
	"context"
	"testing"

	"github.com/stretchr/testify/require"

	"example.com/zeta/internal/config"
)

func TestGuardLocalRefusesAnEmptyEndpoint(t *testing.T) {
	called := false
	run := guardLocal(func(context.Context, Env, []string) error {
		called = true
		return nil
	})
	err := run(context.Background(), Env{}, nil)
	require.ErrorIs(t, err, errEmptyEndpoint)
	require.False(t, called)
}

func TestGuardLocalRunsWithAnEndpoint(t *testing.T) {
	called := false
	run := guardLocal(func(context.Context, Env, []string) error {
		called = true
		return nil
	})
	env := Env{Settings: config.Settings{AWSEndpointURL: "http://localhost:4566"}}
	require.NoError(t, run(context.Background(), env, nil))
	require.True(t, called)
}
