// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'http_providers.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(gatewayClient)
const gatewayClientProvider = GatewayClientProvider._();

final class GatewayClientProvider
    extends $FunctionalProvider<GatewayClient, GatewayClient, GatewayClient>
    with $Provider<GatewayClient> {
  const GatewayClientProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'gatewayClientProvider',
        isAutoDispose: false,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$gatewayClientHash();

  @$internal
  @override
  $ProviderElement<GatewayClient> $createElement($ProviderPointer pointer) =>
      $ProviderElement(pointer);

  @override
  GatewayClient create(Ref ref) {
    return gatewayClient(ref);
  }

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(GatewayClient value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<GatewayClient>(value),
    );
  }
}

String _$gatewayClientHash() => r'577f9b86d78d7cfc96868d09ca8dd51c388f9422';
