package rest

import (
	"context"
	"encoding/json"
	"errors"
	"net"
	"net/http"
	"time"

	"github.com/grpc-ecosystem/grpc-gateway/v2/runtime"
	"google.golang.org/grpc"
	"google.golang.org/grpc/credentials/insecure"
	healthpb "google.golang.org/grpc/health/grpc_health_v1"

	mobilev1 "example.com/zeta/gen/go/mobilegateway/v1"
)

const serviceName = "mobile-gateway"

func Endpoint(grpcAddr string) string {
	host, port, err := net.SplitHostPort(grpcAddr)
	if err != nil {
		return grpcAddr
	}
	if host == "" {
		host = "127.0.0.1"
	}
	return net.JoinHostPort(host, port)
}

func NewHandler(ctx context.Context, grpcEndpoint string) (http.Handler, error) {
	gateway := runtime.NewServeMux()
	options := []grpc.DialOption{grpc.WithTransportCredentials(insecure.NewCredentials())}
	if err := mobilev1.RegisterMobileGatewayServiceHandlerFromEndpoint(ctx, gateway, grpcEndpoint, options); err != nil {
		return nil, err
	}
	conn, err := grpc.NewClient(grpcEndpoint, options...)
	if err != nil {
		return nil, err
	}
	go func() {
		<-ctx.Done()
		_ = conn.Close()
	}()
	health := healthpb.NewHealthClient(conn)
	mux := http.NewServeMux()
	mux.HandleFunc("GET /healthz", func(w http.ResponseWriter, r *http.Request) {
		check, cancel := context.WithTimeout(r.Context(), 2*time.Second)
		defer cancel()
		res, err := health.Check(check, &healthpb.HealthCheckRequest{})
		serving := err == nil && res.GetStatus() == healthpb.HealthCheckResponse_SERVING
		code, state := http.StatusOK, healthpb.HealthCheckResponse_SERVING.String()
		if !serving {
			code, state = http.StatusServiceUnavailable, healthpb.HealthCheckResponse_NOT_SERVING.String()
		}
		w.Header().Set("Content-Type", "application/json")
		w.WriteHeader(code)
		_ = json.NewEncoder(w).Encode(map[string]string{"service": serviceName, "status": state})
	})
	mux.Handle("/", gateway)
	return mux, nil
}

func Serve(ctx context.Context, addr string, handler http.Handler) error {
	server := &http.Server{Addr: addr, Handler: handler, ReadHeaderTimeout: 5 * time.Second}
	go func() {
		<-ctx.Done()
		shutdown, cancel := context.WithTimeout(context.Background(), 5*time.Second)
		defer cancel()
		_ = server.Shutdown(shutdown)
	}()
	if err := server.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
		return err
	}
	return nil
}
