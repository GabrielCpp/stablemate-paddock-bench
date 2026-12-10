class GatewayException implements Exception {
  const GatewayException({
    required this.statusCode,
    required this.code,
    required this.message,
  });

  final int statusCode;
  final int code;
  final String message;

  bool get unauthenticated => statusCode == 401;

  @override
  String toString() => 'GatewayException($statusCode, $code): $message';
}
