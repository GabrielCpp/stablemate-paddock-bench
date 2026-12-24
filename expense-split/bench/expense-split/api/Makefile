.PHONY: generate generate-mocks test lint build

generate:
	go run github.com/oapi-codegen/oapi-codegen/v2/cmd/oapi-codegen@v2.5.1 \
		-generate types -package api -o pkg/api/types.gen.go pkg/api/openapi.yaml
	go run github.com/oapi-codegen/oapi-codegen/v2/cmd/oapi-codegen@v2.5.1 \
		-generate chi-server -package api -o pkg/api/server.gen.go pkg/api/openapi.yaml

generate-mocks:
	GOTOOLCHAIN=go1.25.0 timeout 120 go run github.com/vektra/mockery/v3@v3.7.0

test:
	go test -timeout=30s ./...

lint:
	golangci-lint run

build:
	go build ./...
