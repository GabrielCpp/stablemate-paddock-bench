export PATH := $(HOME)/.pub-cache/bin:$(HOME)/go/bin:$(PATH)

GATEWAY_URL ?= http://10.0.2.2:8060
OIDC_ISSUER ?= http://10.0.2.2:9000
OIDC_CLIENT_ID ?= kappa
DEVICE ?=

DEFINES = \
	--dart-define=GATEWAY_URL=$(GATEWAY_URL) \
	--dart-define=OIDC_ISSUER=$(OIDC_ISSUER) \
	--dart-define=OIDC_CLIENT_ID=$(OIDC_CLIENT_ID)

.PHONY: gen gen-api gen-code get analyze format-check test check run apk

gen: gen-api gen-code

gen-api:
	buf generate
	rm -f lib/api/mobilegateway/v1/mobilegateway.pbserver.dart
	dart format lib/api

gen-code: get
	flutter gen-l10n
	dart run build_runner build --force-jit

get:
	flutter pub get

analyze:
	flutter analyze

format-check:
	dart format --output=none --set-exit-if-changed lib test

test:
	flutter test

check: format-check analyze test

run:
	flutter run $(if $(DEVICE),-d $(DEVICE)) $(DEFINES)

apk:
	flutter build apk --debug $(DEFINES)
