import 'package:http/http.dart' as http;
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../auth/auth_providers.dart';
import '../../state/auth/auth_store.dart';
import 'gateway_client.dart';
import 'gateway_http.dart';

part 'http_providers.g.dart';

@Riverpod(keepAlive: true)
GatewayClient gatewayClient(Ref ref) {
  final httpClient = http.Client();
  ref.onDispose(httpClient.close);
  return GatewayClient(
    GatewayHttp(
      baseUrl: ref.watch(appConfigProvider).gatewayUrl,
      accessToken: () => ref.read(authStoreProvider)?.accessToken,
      refresh: () => ref.read(authStoreProvider.notifier).refresh(),
      client: httpClient,
    ),
  );
}
