package auth

import (
	"context"
	"strings"

	"github.com/google/uuid"
	"google.golang.org/grpc"
	"google.golang.org/grpc/metadata"

	"example.com/zeta/internal/apperr"
)

const (
	MetadataRequestID = "x-request-id"
	MetadataService   = "x-service-name"
)

func skipped(method string) bool {
	return strings.HasPrefix(method, "/grpc.health.") || strings.HasPrefix(method, "/grpc.reflection.")
}

func UnaryServerInterceptor(verifier *Verifier) grpc.UnaryServerInterceptor {
	return func(ctx context.Context, req any, info *grpc.UnaryServerInfo, next grpc.UnaryHandler) (any, error) {
		if skipped(info.FullMethod) {
			return next(ctx, req)
		}
		ctx, err := authenticate(ctx, verifier)
		if err != nil {
			return nil, err
		}
		return next(ctx, req)
	}
}

func StreamServerInterceptor(verifier *Verifier) grpc.StreamServerInterceptor {
	return func(srv any, stream grpc.ServerStream, info *grpc.StreamServerInfo, next grpc.StreamHandler) error {
		if skipped(info.FullMethod) {
			return next(srv, stream)
		}
		ctx, err := authenticate(stream.Context(), verifier)
		if err != nil {
			return err
		}
		return next(srv, &wrappedStream{ServerStream: stream, ctx: ctx})
	}
}

type wrappedStream struct {
	grpc.ServerStream
	ctx context.Context
}

func (w *wrappedStream) Context() context.Context {
	return w.ctx
}

func authenticate(ctx context.Context, verifier *Verifier) (context.Context, error) {
	md, _ := metadata.FromIncomingContext(ctx)
	requestID := first(md, MetadataRequestID)
	if requestID == "" {
		requestID = uuid.NewString()
	}
	ctx = WithRequestID(ctx, requestID)
	if verifier == nil {
		return nil, apperr.Unauthenticated("token verification is not configured")
	}
	raw, ok := BearerToken(first(md, "authorization"))
	if !ok {
		return nil, apperr.Unauthenticated("missing credentials")
	}
	claims, err := verifier.Verify(ctx, raw)
	if err != nil {
		return nil, err
	}
	token := Token{Raw: raw}
	if claims.Role == RoleSystem {
		if name := first(md, MetadataService); name != "" {
			claims.Sub = ServiceActor(name)
			token.Service = name
		}
	}
	return WithToken(WithClaims(ctx, claims), token), nil
}

func Require(ctx context.Context) (Claims, error) {
	claims, ok := FromContext(ctx)
	if !ok {
		return Claims{}, apperr.Unauthenticated("missing credentials")
	}
	return claims, nil
}

func UnaryClientInterceptor() grpc.UnaryClientInterceptor {
	return func(ctx context.Context, method string, req, reply any, cc *grpc.ClientConn, invoker grpc.UnaryInvoker, opts ...grpc.CallOption) error {
		return invoker(outgoing(ctx), method, req, reply, cc, opts...)
	}
}

func StreamClientInterceptor() grpc.StreamClientInterceptor {
	return func(ctx context.Context, desc *grpc.StreamDesc, cc *grpc.ClientConn, method string, streamer grpc.Streamer, opts ...grpc.CallOption) (grpc.ClientStream, error) {
		return streamer(outgoing(ctx), desc, cc, method, opts...)
	}
}

func outgoing(ctx context.Context) context.Context {
	pairs := []string{}
	if token, ok := TokenFrom(ctx); ok {
		pairs = append(pairs, "authorization", "Bearer "+token.Raw)
		if token.Service != "" {
			pairs = append(pairs, MetadataService, token.Service)
		}
	}
	if id := RequestID(ctx); id != "" {
		pairs = append(pairs, MetadataRequestID, id)
	}
	if len(pairs) == 0 {
		return ctx
	}
	return metadata.AppendToOutgoingContext(ctx, pairs...)
}

func first(md metadata.MD, key string) string {
	if values := md.Get(key); len(values) > 0 {
		return values[0]
	}
	return ""
}
