import 'package:flutter/material.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:go_router/go_router.dart';
import 'package:kappa/api/zeta_api.dart';
import 'package:kappa/core/config/provider_retry.dart';
import 'package:kappa/core/http/gateway_client.dart';
import 'package:kappa/core/http/http_providers.dart';
import 'package:kappa/core/theme/design_system.dart';
import 'package:kappa/l10n/generated/app_localizations.dart';
import 'package:mocktail/mocktail.dart';
import 'package:protobuf/well_known_types/google/protobuf/timestamp.pb.dart';

class FakeGatewayClient extends Mock implements GatewayClient {}

Timestamp at(int hour) {
  return Timestamp.fromDateTime(DateTime.utc(2026, 10, 20, hour));
}

TicketSummary buildSummary({
  String id = 'ticket-1',
  String title = 'Laptop will not boot',
  String status = 'open',
  String statusLabel = '',
  String category = 'hardware',
  int hour = 9,
}) {
  return TicketSummary(
    id: id,
    title: title,
    status: status,
    statusLabel: statusLabel,
    category: category,
    priority: 'normal',
    updatedAt: at(hour),
  );
}

TicketComment buildComment({
  String id = 'comment-1',
  String authorName = 'Alex Agent',
  String body = 'Which dock model do you have?',
  bool mine = false,
  int hour = 11,
}) {
  return TicketComment(
    id: id,
    authorName: authorName,
    body: body,
    mine: mine,
    createdAt: at(hour),
  );
}

Future<void> pumpScreen(
  WidgetTester tester, {
  required Widget screen,
  required FakeGatewayClient client,
  Map<String, WidgetBuilder> extraRoutes = const {},
}) async {
  final router = GoRouter(
    routes: [
      GoRoute(path: '/', builder: (context, state) => screen),
      for (final entry in extraRoutes.entries)
        GoRoute(
          path: entry.key,
          builder: (context, state) => entry.value(context),
        ),
    ],
  );
  addTearDown(router.dispose);
  final List<Override> overrides = [
    gatewayClientProvider.overrideWithValue(client),
  ];
  await tester.pumpWidget(
    ProviderScope(
      retry: noAutomaticRetry,
      overrides: overrides,
      child: MaterialApp.router(
        theme: AppTheme.light(),
        routerConfig: router,
        localizationsDelegates: const [
          AppLocalizations.delegate,
          GlobalMaterialLocalizations.delegate,
          GlobalWidgetsLocalizations.delegate,
          GlobalCupertinoLocalizations.delegate,
        ],
        supportedLocales: AppLocalizations.supportedLocales,
      ),
    ),
  );
}
