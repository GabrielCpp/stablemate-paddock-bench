FROM golang:1.25-alpine AS api
WORKDIR /src
COPY api/go.mod api/go.sum ./
RUN go mod download
COPY api/ ./
RUN CGO_ENABLED=0 go build -o /out/expense-split ./cmd/server

FROM alpine:3.20
RUN adduser -D -u 10001 app
COPY --from=api /out/expense-split /usr/local/bin/expense-split
USER app
EXPOSE 18080
ENTRYPOINT ["/usr/local/bin/expense-split"]
