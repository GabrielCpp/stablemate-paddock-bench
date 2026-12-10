import 'dart:convert';

import 'package:flutter_test/flutter_test.dart';
import 'package:http/http.dart' as http;
import 'package:http/testing.dart';
import 'package:kappa/core/http/gateway_exception.dart';
import 'package:kappa/core/http/gateway_http.dart';

void main() {
  const unauthenticated = '{"code":16,"message":"bad token","details":[]}';

  GatewayHttp build({
    required MockClientHandler handler,
    String? Function()? token,
    Future<bool> Function()? refresh,
  }) {
    return GatewayHttp(
      baseUrl: 'http://gateway.example.com:8060',
      accessToken: token ?? () => 'token-1',
      refresh: refresh ?? () async => true,
      client: MockClient(handler),
    );
  }

  group('GatewayHttp', () {
    test('attaches the access token as a bearer header', () async {
      late http.Request seen;
      final gateway = build(
        handler: (request) async {
          seen = request;
          return http.Response('{}', 200);
        },
      );
      await gateway.send('GET', '/v1/home');
      expect(seen.headers['authorization'], 'Bearer token-1');
      expect(seen.url.toString(), 'http://gateway.example.com:8060/v1/home');
    });

    test('sends no header while signed out', () async {
      late http.Request seen;
      final gateway = build(
        token: () => null,
        handler: (request) async {
          seen = request;
          return http.Response('{}', 200);
        },
      );
      await gateway.send('GET', '/v1/home');
      expect(seen.headers.containsKey('authorization'), isFalse);
    });

    test('sends a body as json and a query on the url', () async {
      late http.Request seen;
      final gateway = build(
        handler: (request) async {
          seen = request;
          return http.Response('{}', 200);
        },
      );
      await gateway.send(
        'POST',
        '/v1/tickets',
        query: {'page_size': '5'},
        body: {'title': 'Laptop'},
      );
      expect(seen.url.query, 'page_size=5');
      expect(jsonDecode(seen.body), {'title': 'Laptop'});
      expect(seen.headers['content-type'], contains('application/json'));
    });

    test('refreshes once on a 401 and retries with the new token', () async {
      var token = 'stale';
      var refreshes = 0;
      final sent = <String?>[];
      final gateway = build(
        token: () => token,
        refresh: () async {
          refreshes++;
          token = 'fresh';
          return true;
        },
        handler: (request) async {
          sent.add(request.headers['authorization']);
          if (sent.length == 1) {
            return http.Response(unauthenticated, 401);
          }
          return http.Response('{"displayName":"Dana"}', 200);
        },
      );

      final result = await gateway.send('GET', '/v1/home');

      expect(result['displayName'], 'Dana');
      expect(refreshes, 1);
      expect(sent, ['Bearer stale', 'Bearer fresh']);
    });

    test('rethrows the 401 when the refresh fails', () async {
      var calls = 0;
      final gateway = build(
        refresh: () async => false,
        handler: (request) async {
          calls++;
          return http.Response(unauthenticated, 401);
        },
      );

      await expectLater(
        gateway.send('GET', '/v1/home'),
        throwsA(
          isA<GatewayException>()
              .having((e) => e.statusCode, 'statusCode', 401)
              .having((e) => e.code, 'code', 16)
              .having((e) => e.message, 'message', 'bad token'),
        ),
      );
      expect(calls, 1);
    });

    test('does not refresh for other errors', () async {
      var refreshes = 0;
      final gateway = build(
        refresh: () async {
          refreshes++;
          return true;
        },
        handler: (request) async => http.Response(
          '{"code":14,"message":"unavailable","details":[]}',
          503,
        ),
      );

      await expectLater(
        gateway.send('GET', '/v1/home'),
        throwsA(isA<GatewayException>()),
      );
      expect(refreshes, 0);
    });

    test('gives up after a second 401', () async {
      var calls = 0;
      final gateway = build(
        handler: (request) async {
          calls++;
          return http.Response(unauthenticated, 401);
        },
      );

      await expectLater(
        gateway.send('GET', '/v1/home'),
        throwsA(isA<GatewayException>()),
      );
      expect(calls, 2);
    });
  });
}
