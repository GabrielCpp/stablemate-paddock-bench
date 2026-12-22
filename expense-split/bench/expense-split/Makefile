.PHONY: lint test

lint:
	cd api && golangci-lint run

test:
	cd api && go test -timeout=60s ./...
