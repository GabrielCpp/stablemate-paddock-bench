import 'dart:convert';

import 'package:http/http.dart' as http;

import 'gateway_exception.dart';

typedef AccessTokenReader = String? Function();
typedef TokenRefresher = Future<bool> Function();

class GatewayHttp {
  GatewayHttp({
    required this.baseUrl,
    required this.accessToken,
    required this.refresh,
    required http.Client client,
  }) : _client = client;

  final String baseUrl;
  final AccessTokenReader accessToken;
  final TokenRefresher refresh;
  final http.Client _client;

  Future<Map<String, Object?>> send(
    String method,
    String path, {
    Map<String, String> query = const {},
    Object? body,
  }) async {
    try {
      return await _once(method, path, query, body);
    } on GatewayException catch (error) {
      if (!error.unauthenticated) rethrow;
      if (!await refresh()) rethrow;
      return _once(method, path, query, body);
    }
  }

  Future<Map<String, Object?>> _once(
    String method,
    String path,
    Map<String, String> query,
    Object? body,
  ) async {
    final base = baseUrl.endsWith('/')
        ? baseUrl.substring(0, baseUrl.length - 1)
        : baseUrl;
    var uri = Uri.parse('$base$path');
    if (query.isNotEmpty) uri = uri.replace(queryParameters: query);
    final request = http.Request(method, uri);
    final token = accessToken();
    if (token != null) request.headers['authorization'] = 'Bearer $token';
    request.headers['accept'] = 'application/json';
    if (body != null) {
      request.headers['content-type'] = 'application/json';
      request.body = jsonEncode(body);
    }
    final response = await http.Response.fromStream(
      await _client.send(request),
    );
    final decoded = response.body.isEmpty
        ? const <String, Object?>{}
        : jsonDecode(utf8.decode(response.bodyBytes));
    final json = decoded is Map<String, Object?>
        ? decoded
        : const <String, Object?>{};
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw GatewayException(
        statusCode: response.statusCode,
        code: json['code'] is int ? json['code']! as int : -1,
        message: json['message'] is String
            ? json['message']! as String
            : response.reasonPhrase ?? '',
      );
    }
    return json;
  }
}
