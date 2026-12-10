SERVICES := ticket user notifications asset sla knowledge attachment audit reporting mobile-gateway dynamostream
TOOLS := zeta oidc-mock messaging-stub push-stub
COMPOSE := docker compose
export PATH := $(HOME)/.local/go/bin:$(HOME)/go/bin:$(PATH)
ifneq (,$(wildcard .env))
include .env
else
include .env.example
endif
export

.PHONY: gen build test test-integration lint up down seed reset smoke

gen:
	buf generate

build:
	@mkdir -p bin
	@for svc in $(SERVICES) $(TOOLS); do go build -o bin/zeta-$$svc ./cmd/$$svc || exit 1; done

test:
	go test ./...

test-integration:
	go test -tags integration ./...

lint:
	buf lint
	go vet ./...
	go vet -tags integration ./...

up:
	$(COMPOSE) up -d --build --wait

down:
	$(COMPOSE) down --volumes --remove-orphans

seed:
	go run ./cmd/zeta seed

reset:
	go run ./cmd/zeta reset

smoke:
	go run ./cmd/zeta smoke

# >>> farrier: agent launcher include (generated) >>>
# Surfaces agent-install / agent-check from the generated
# launcher. Re-created by `farrier install`; remove this block to opt out.
-include .agents/agents.mk
# <<< farrier: agent launcher include <<<
