import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/api/zeta_api.dart';
import 'package:kappa/auth/auth_providers.dart';
import 'package:kappa/auth/session.dart';
import 'package:kappa/core/http/http_providers.dart';
import 'package:kappa/state/notifications/notifications_store.dart';
import 'package:mocktail/mocktail.dart';

import 'support/harness.dart';

void main() {
  TestWidgetsFlutterBinding.ensureInitialized();

  late FakeGatewayClient client;
  late ProviderContainer container;

  setUpAll(() {
    registerFallbackValue(RegisterDeviceRequest());
  });

  setUp(() {
    client = FakeGatewayClient();
    when(
      () => client.registerDevice(any()),
    ).thenAnswer((_) async => RegisterDeviceResponse());
    container = ProviderContainer(
      overrides: [
        gatewayClientProvider.overrideWithValue(client),
        initialSessionProvider.overrideWithValue(
          const Session(accessToken: 'token-1'),
        ),
      ],
    );
    addTearDown(container.dispose);
  });

  void answer(List<InboxItem> items, int unread) {
    when(
      () => client.listNotifications(pageSize: any(named: 'pageSize')),
    ).thenAnswer(
      (_) async => ListNotificationsResponse(items: items, unreadCount: unread),
    );
  }

  test('the first poll sets the badge and shows no banner', () async {
    answer([InboxItem(id: 'a', title: 'Old', createdAt: at(8))], 1);
    final store = container.read(notificationsStoreProvider.notifier);
    await Future<void>.delayed(Duration.zero);
    await store.poll();

    final state = container.read(notificationsStoreProvider);
    expect(state.unreadCount, 1);
    expect(state.banners, isEmpty);
  });

  test('a newer notification shows one banner and bumps the badge', () async {
    answer([InboxItem(id: 'a', title: 'Old', createdAt: at(8))], 1);
    final store = container.read(notificationsStoreProvider.notifier);
    await Future<void>.delayed(Duration.zero);
    await store.poll();

    answer([
      InboxItem(id: 'b', title: 'Alex replied', createdAt: at(10)),
      InboxItem(id: 'a', title: 'Old', createdAt: at(8)),
    ], 2);
    await store.poll();
    await store.poll();

    final state = container.read(notificationsStoreProvider);
    expect(state.banners.map((item) => item.id), ['b']);
    expect(state.arrivals, 1);
    expect(state.unreadCount, 2);
  });
}
