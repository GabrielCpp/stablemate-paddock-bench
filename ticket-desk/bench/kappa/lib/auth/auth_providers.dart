import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../core/config/app_config.dart';
import 'identity_provider.dart';
import 'session.dart';
import 'session_storage.dart';

part 'auth_providers.g.dart';

@Riverpod(keepAlive: true)
AppConfig appConfig(Ref ref) => AppConfig.fromEnvironment();

@Riverpod(keepAlive: true)
IdentityProvider identityProvider(Ref ref) {
  return AppAuthIdentityProvider(config: ref.watch(appConfigProvider));
}

@Riverpod(keepAlive: true)
SessionStorage sessionStorage(Ref ref) => SecureSessionStorage();

@Riverpod(keepAlive: true)
Session? initialSession(Ref ref) => null;
