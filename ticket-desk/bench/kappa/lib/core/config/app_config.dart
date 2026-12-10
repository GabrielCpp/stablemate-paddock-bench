class AppConfig {
  const AppConfig({
    required this.gatewayUrl,
    required this.oidcIssuer,
    required this.oidcClientId,
    this.redirectUri = 'com.example.kappa:/oauthredirect',
  });

  factory AppConfig.fromEnvironment() => const AppConfig(
    gatewayUrl: String.fromEnvironment(
      'GATEWAY_URL',
      defaultValue: 'http://10.0.2.2:8060',
    ),
    oidcIssuer: String.fromEnvironment(
      'OIDC_ISSUER',
      defaultValue: 'http://10.0.2.2:9000',
    ),
    oidcClientId: String.fromEnvironment(
      'OIDC_CLIENT_ID',
      defaultValue: 'kappa',
    ),
  );

  final String gatewayUrl;
  final String oidcIssuer;
  final String oidcClientId;
  final String redirectUri;

  String get gatewayHost => Uri.parse(gatewayUrl).host;

  String get authorizationEndpoint => '${_issuerBase()}/authorize';

  String get tokenEndpoint => '${_issuerBase()}/token';

  String _issuerBase() => oidcIssuer.endsWith('/')
      ? oidcIssuer.substring(0, oidcIssuer.length - 1)
      : oidcIssuer;
}
