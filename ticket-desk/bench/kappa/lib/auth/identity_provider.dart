import 'package:flutter_appauth/flutter_appauth.dart';

import '../core/config/app_config.dart';
import 'session.dart';

abstract interface class IdentityProvider {
  Future<Session> signIn();

  Future<Session> refresh(Session session);
}

class AppAuthIdentityProvider implements IdentityProvider {
  AppAuthIdentityProvider({required this.config, FlutterAppAuth? appAuth})
    : _appAuth = appAuth ?? const FlutterAppAuth();

  static const List<String> scopes = [
    'openid',
    'profile',
    'email',
    'offline_access',
  ];

  final AppConfig config;
  final FlutterAppAuth _appAuth;

  AuthorizationServiceConfiguration get _service =>
      AuthorizationServiceConfiguration(
        authorizationEndpoint: config.authorizationEndpoint,
        tokenEndpoint: config.tokenEndpoint,
      );

  bool get _insecure => config.oidcIssuer.startsWith('http://');

  @override
  Future<Session> signIn() async {
    final response = await _appAuth.authorizeAndExchangeCode(
      AuthorizationTokenRequest(
        config.oidcClientId,
        config.redirectUri,
        serviceConfiguration: _service,
        scopes: scopes,
        allowInsecureConnections: _insecure,
      ),
    );
    return _toSession(
      accessToken: response.accessToken,
      refreshToken: response.refreshToken,
      idToken: response.idToken,
      expiresAt: response.accessTokenExpirationDateTime,
    );
  }

  @override
  Future<Session> refresh(Session session) async {
    final response = await _appAuth.token(
      TokenRequest(
        config.oidcClientId,
        config.redirectUri,
        serviceConfiguration: _service,
        refreshToken: session.refreshToken,
        scopes: scopes,
        allowInsecureConnections: _insecure,
      ),
    );
    return _toSession(
      accessToken: response.accessToken,
      refreshToken: response.refreshToken ?? session.refreshToken,
      idToken: response.idToken ?? session.idToken,
      expiresAt: response.accessTokenExpirationDateTime,
    );
  }

  Session _toSession({
    required String? accessToken,
    required String? refreshToken,
    required String? idToken,
    required DateTime? expiresAt,
  }) {
    if (accessToken == null || accessToken.isEmpty) {
      throw StateError('The issuer returned no access token');
    }
    return Session(
      accessToken: accessToken,
      refreshToken: refreshToken ?? '',
      idToken: idToken ?? '',
      expiresAt: expiresAt,
    );
  }
}
