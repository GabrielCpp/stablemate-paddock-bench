import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/api/zeta_api.dart';
import 'package:kappa/auth/auth_providers.dart';
import 'package:kappa/auth/session.dart';
import 'package:kappa/core/http/http_providers.dart';
import 'package:kappa/state/notifications/notifications_store.dart';
import 'package:kappa/state/tickets/ticket_detail_store.dart';
import 'package:mocktail/mocktail.dart';

import 'support/harness.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  setUpAll(() {
    registerFallbackValue(RegisterDeviceRequest());
  });

  test('a notification on the open ticket reloads its detail', () async {
    final client = FakeGatewayClient();
    when(
      () => client.registerDevice(any()),
    ).thenAnswer((_) async => RegisterDeviceResponse());
    when(() => client.getTicketDetail('TD-7')).thenAnswer(
      (_) async => GetTicketDetailResponse(ticket: buildSummary(id: 'TD-7')),
    );
    var round = 0;
    when(
      () => client.listNotifications(pageSize: any(named: 'pageSize')),
    ).thenAnswer((_) async {
      round++;
      return ListNotificationsResponse(
        items: [
          InboxItem(id: 'a', createdAt: at(8)),
          if (round > 1)
            InboxItem(id: 'b', ticketId: 'TD-7', createdAt: at(10)),
        ],
        unreadCount: round,
      );
    });
    final container = ProviderContainer(
      overrides: [
        gatewayClientProvider.overrideWithValue(client),
        initialSessionProvider.overrideWithValue(
          const Session(accessToken: 'token-1'),
        ),
      ],
    );
    addTearDown(container.dispose);
    container.listen(ticketDetailStoreProvider('TD-7'), (_, _) {});
    final store = container.read(notificationsStoreProvider.notifier);
    await Future<void>.delayed(Duration.zero);
    await container.read(ticketDetailStoreProvider('TD-7').future);
    await store.poll();
    await Future<void>.delayed(Duration.zero);

    verify(() => client.getTicketDetail('TD-7')).called(2);
  });
}
