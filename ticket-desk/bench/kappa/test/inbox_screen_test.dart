import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/api/zeta_api.dart';
import 'package:kappa/features/inbox/screens/inbox_screen.dart';
import 'package:mocktail/mocktail.dart';

import 'support/harness.dart';

void main() {
  late FakeGatewayClient client;

  setUp(() {
    client = FakeGatewayClient();
  });

  testWidgets('toggles the inbox between newest first and oldest first', (
    tester,
  ) async {
    when(() => client.listNotifications()).thenAnswer(
      (_) async => ListNotificationsResponse(
        items: [
          InboxItem(id: 'a', title: 'Older note', createdAt: at(6)),
          InboxItem(id: 'b', title: 'Newer note', createdAt: at(12)),
        ],
      ),
    );

    await pumpScreen(tester, screen: const InboxScreen(), client: client);
    await tester.pumpAndSettle();

    expect(
      tester.getTopLeft(find.text('Newer note')).dy,
      lessThan(tester.getTopLeft(find.text('Older note')).dy),
    );

    await tester.tap(find.byTooltip('Show oldest first'));
    await tester.pumpAndSettle();

    expect(
      tester.getTopLeft(find.text('Older note')).dy,
      lessThan(tester.getTopLeft(find.text('Newer note')).dy),
    );
  });
}
