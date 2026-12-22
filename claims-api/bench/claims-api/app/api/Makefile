# Regenerating the server from the contract.
#
# `gen/` is committed, so a build needs no generator and no network for one. The generator is
# pinned by `@version` here, so the pin and the invocation cannot drift apart.

OAPI_CODEGEN := go run github.com/oapi-codegen/oapi-codegen/v2/cmd/oapi-codegen@v2.5.1

.PHONY: generate
generate:
	$(OAPI_CODEGEN) -generate types -package gen -o gen/types.gen.go openapi.yml
	$(OAPI_CODEGEN) -generate chi-server -package gen -o gen/server.gen.go openapi.yml
