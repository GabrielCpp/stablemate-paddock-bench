package runtime

import (
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"log/slog"
	"net"
	"net/http"
	"os"
	"os/signal"
	"sort"
	"strings"
	"syscall"
	"time"

	"github.com/spf13/cobra"
	"golang.org/x/sync/errgroup"

	"example.com/zeta/internal/config"
	"example.com/zeta/internal/logging"
)

type Runner func(ctx context.Context) error

type ServeBuilder func(ctx context.Context, settings config.Settings, logger *slog.Logger) (Runner, error)

type HandlerBuilder func(ctx context.Context, settings config.Settings, logger *slog.Logger) (map[string]Runner, error)

type Env struct {
	Settings config.Settings
	Logger   *slog.Logger
}

func NewRoot(use, short string, children ...*cobra.Command) *cobra.Command {
	root := &cobra.Command{Use: use, Short: short, SilenceUsage: true}
	root.AddCommand(healthCommand())
	root.AddCommand(children...)
	return root
}

func Execute(root *cobra.Command) {
	ctx, stop := signal.NotifyContext(context.Background(), syscall.SIGINT, syscall.SIGTERM)
	defer stop()
	if err := root.ExecuteContext(ctx); err != nil {
		fmt.Fprintln(os.Stderr, "error:", err)
		stop()
		os.Exit(1)
	}
}

func LoadEnv() (Env, error) {
	settings, err := config.Load()
	if err != nil {
		return Env{}, err
	}
	return Env{Settings: settings, Logger: logging.New(os.Stderr, settings.LogLevel)}, nil
}

func Operator(use, short string, args cobra.PositionalArgs, run func(ctx context.Context, env Env, args []string) error) *cobra.Command {
	return &cobra.Command{
		Use:   use,
		Short: short,
		Args:  args,
		RunE: func(cmd *cobra.Command, args []string) error {
			env, err := LoadEnv()
			if err != nil {
				return err
			}
			return guardLocal(run)(cmd.Context(), env, args)
		},
	}
}

var errEmptyEndpoint = errors.New("AWS_ENDPOINT_URL is empty: zeta operator commands run against the local stack only; load .env first")

func guardLocal(run func(ctx context.Context, env Env, args []string) error) func(ctx context.Context, env Env, args []string) error {
	return func(ctx context.Context, env Env, args []string) error {
		if env.Settings.AWSEndpointURL == "" {
			return errEmptyEndpoint
		}
		return run(ctx, env, args)
	}
}

func ServeCommand(build ServeBuilder) *cobra.Command {
	return &cobra.Command{
		Use:   "serve",
		Short: "Start the gRPC server",
		Args:  cobra.NoArgs,
		RunE: func(cmd *cobra.Command, _ []string) error {
			env, err := LoadEnv()
			if err != nil {
				return err
			}
			runner, err := build(cmd.Context(), env.Settings, env.Logger)
			if err != nil {
				return err
			}
			return runAll(cmd.Context(), env, map[string]Runner{"serve": runner})
		},
	}
}

func HandleCommand(names []string, build HandlerBuilder) *cobra.Command {
	sorted := append([]string(nil), names...)
	sort.Strings(sorted)
	return &cobra.Command{
		Use:       "handle <name>...",
		Short:     "Run one or more handlers: " + strings.Join(sorted, ", "),
		Args:      cobra.MatchAll(cobra.MinimumNArgs(1), cobra.OnlyValidArgs),
		ValidArgs: sorted,
		RunE: func(cmd *cobra.Command, args []string) error {
			env, err := LoadEnv()
			if err != nil {
				return err
			}
			available, err := build(cmd.Context(), env.Settings, env.Logger)
			if err != nil {
				return err
			}
			selected := make(map[string]Runner, len(args))
			for _, name := range args {
				selected[name] = available[name]
			}
			return runAll(cmd.Context(), env, selected)
		},
	}
}

func runAll(ctx context.Context, env Env, runners map[string]Runner) error {
	group, ctx := errgroup.WithContext(ctx)
	group.Go(func() error {
		return serveHealth(ctx, env.Settings.HealthAddr)
	})
	for name, runner := range runners {
		group.Go(func() error {
			env.Logger.Info("starting", "runner", name)
			err := runner(ctx)
			env.Logger.Info("stopped", "runner", name)
			return err
		})
	}
	return group.Wait()
}

func serveHealth(ctx context.Context, addr string) error {
	mux := http.NewServeMux()
	mux.HandleFunc("/healthz", func(w http.ResponseWriter, _ *http.Request) {
		w.WriteHeader(http.StatusOK)
	})
	server := &http.Server{Addr: addr, Handler: mux, ReadHeaderTimeout: 5 * time.Second}
	go func() {
		<-ctx.Done()
		shutdown, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancel()
		_ = server.Shutdown(shutdown)
	}()
	if err := server.ListenAndServe(); err != nil && err != http.ErrServerClosed {
		return err
	}
	return nil
}

func healthCommand() *cobra.Command {
	return &cobra.Command{
		Use:   "health",
		Short: "Exit 0 when the local process reports healthy",
		Args:  cobra.NoArgs,
		RunE: func(cmd *cobra.Command, _ []string) error {
			settings, err := config.Load()
			if err != nil {
				return err
			}
			host, port, err := net.SplitHostPort(settings.HealthAddr)
			if err != nil {
				return err
			}
			if host == "" {
				host = "127.0.0.1"
			}
			ctx, cancel := context.WithTimeout(cmd.Context(), 3*time.Second)
			defer cancel()
			req, err := http.NewRequestWithContext(ctx, http.MethodGet, "http://"+net.JoinHostPort(host, port)+"/healthz", nil)
			if err != nil {
				return err
			}
			resp, err := http.DefaultClient.Do(req)
			if err != nil {
				return err
			}
			defer resp.Body.Close()
			if resp.StatusCode != http.StatusOK {
				return fmt.Errorf("unhealthy: %s", resp.Status)
			}
			return nil
		},
	}
}

func PrintJSON(v any) error {
	enc := json.NewEncoder(os.Stdout)
	enc.SetIndent("", "  ")
	return enc.Encode(v)
}
