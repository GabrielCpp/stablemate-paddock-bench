package grpcx

import (
	"context"
	"errors"
	"fmt"
	"log/slog"
	"net"
	"runtime/debug"
	"time"

	"google.golang.org/grpc"
	"google.golang.org/grpc/codes"
	"google.golang.org/grpc/credentials/insecure"
	"google.golang.org/grpc/health"
	healthpb "google.golang.org/grpc/health/grpc_health_v1"
	"google.golang.org/grpc/reflection"
	"google.golang.org/grpc/status"

	"example.com/zeta/internal/apperr"
	"example.com/zeta/internal/auth"
	"example.com/zeta/internal/config"
)

func NewServer(logger *slog.Logger, verifier *auth.Verifier, register func(grpc.ServiceRegistrar)) *grpc.Server {
	server := grpc.NewServer(
		grpc.ChainUnaryInterceptor(
			recoverInterceptor(logger),
			errorInterceptor(),
			auth.UnaryServerInterceptor(verifier),
			loggingInterceptor(logger),
		),
		grpc.ChainStreamInterceptor(
			streamErrorInterceptor(),
			auth.StreamServerInterceptor(verifier),
		),
	)
	register(server)
	healthpb.RegisterHealthServer(server, health.NewServer())
	reflection.Register(server)
	return server
}

func Serve(ctx context.Context, addr string, server *grpc.Server) error {
	listener, err := net.Listen("tcp", addr)
	if err != nil {
		return err
	}
	go func() {
		<-ctx.Done()
		stopped := make(chan struct{})
		go func() {
			server.GracefulStop()
			close(stopped)
		}()
		select {
		case <-stopped:
		case <-time.After(10 * time.Second):
			server.Stop()
		}
	}()
	if err := server.Serve(listener); err != nil && !errors.Is(err, grpc.ErrServerStopped) {
		return err
	}
	return nil
}

func ToStatus(err error) error {
	if err == nil {
		return nil
	}
	if _, ok := status.FromError(err); ok && status.Code(err) != codes.Unknown {
		return err
	}
	kind, ok := apperr.KindOf(err)
	if !ok {
		return status.Error(codes.Internal, "internal error")
	}
	var appErr *apperr.Error
	_ = errors.As(err, &appErr)
	message := appErr.Message
	switch kind {
	case apperr.KindInvalid:
		return status.Error(codes.InvalidArgument, message)
	case apperr.KindNotFound:
		return status.Error(codes.NotFound, message)
	case apperr.KindConflict:
		return status.Error(codes.FailedPrecondition, message)
	case apperr.KindForbidden:
		return status.Error(codes.PermissionDenied, message)
	case apperr.KindUnauthenticated:
		return status.Error(codes.Unauthenticated, message)
	case apperr.KindUnavailable:
		return status.Error(codes.Unavailable, message)
	}
	return status.Error(codes.Internal, "internal error")
}

func errorInterceptor() grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, _ *grpc.UnaryServerInfo, next grpc.UnaryHandler) (any, error) {
		resp, err := next(ctx, req)
		return resp, ToStatus(err)
	}
}

func loggingInterceptor(logger *slog.Logger) grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, next grpc.UnaryHandler) (any, error) {
		started := time.Now()
		resp, err := next(ctx, req)
		attrs := []any{
			"method", info.FullMethod,
			"code", status.Code(ToStatus(err)).String(),
			"duration_ms", time.Since(started).Milliseconds(),
		}
		if claims, ok := auth.FromContext(ctx); ok {
			attrs = append(attrs, "sub", claims.Sub, "role", string(claims.Role))
		}
		if err != nil && status.Code(ToStatus(err)) == codes.Internal {
			attrs = append(attrs, "error", err.Error())
			logger.ErrorContext(ctx, "rpc failed", attrs...)
		} else {
			logger.InfoContext(ctx, "rpc", attrs...)
		}
		return resp, err
	}
}

func recoverInterceptor(logger *slog.Logger) grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, next grpc.UnaryHandler) (resp any, err error) {
		defer func() {
			if r := recover(); r != nil {
				logger.ErrorContext(ctx, "rpc panic", "method", info.FullMethod, "panic", fmt.Sprint(r), "stack", string(debug.Stack()))
				err = status.Error(codes.Internal, "internal error")
			}
		}()
		return next(ctx, req)
	}
}

func streamErrorInterceptor() grpc.StreamServerInterceptor {
	return func(srv any, stream grpc.ServerStream, _ *grpc.StreamServerInfo, next grpc.StreamHandler) error {
		return ToStatus(next(srv, stream))
	}
}

func Dial(addr string) (*grpc.ClientConn, error) {
	return grpc.NewClient(addr,
		grpc.WithTransportCredentials(insecure.NewCredentials()),
		grpc.WithChainUnaryInterceptor(auth.UnaryClientInterceptor()),
		grpc.WithChainStreamInterceptor(auth.StreamClientInterceptor()),
	)
}

func Verifier(settings config.Settings) *auth.Verifier {
	return auth.NewVerifier(auth.Options{
		Issuer:       settings.OIDCIssuer,
		Audience:     settings.OIDCAudience,
		JWKSURL:      settings.OIDCJWKSURL,
		ServiceToken: settings.ServiceToken.Reveal(),
	})
}

func DialService(settings config.Settings, name string) (*grpc.ClientConn, error) {
	return Dial(settings.ServiceAddr(name))
}
