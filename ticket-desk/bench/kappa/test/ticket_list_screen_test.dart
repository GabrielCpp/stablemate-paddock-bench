import 'dart:async';

import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/api/zeta_api.dart';
import 'package:kappa/core/widgets/widgets.dart';
import 'package:kappa/features/tickets/screens/ticket_list_screen.dart';
import 'package:mocktail/mocktail.dart';

import 'support/harness.dart';

void main() {
  late FakeGatewayClient client;

  setUp(() {
    client = FakeGatewayClient();
  });

  Future<void> pumpList(WidgetTester tester) {
    return pumpScreen(
      tester,
      screen: const TicketListScreen(),
      client: client,
      extraRoutes: {
        '/tickets/new': (_) => const Scaffold(body: Text('new ticket page')),
        '/tickets/:id': (_) => const Scaffold(body: Text('detail page')),
      },
    );
  }

  testWidgets('shows the newest ticket first with its status', (tester) async {
    when(
      () => client.listMyTickets(pageToken: any(named: 'pageToken')),
    ).thenAnswer(
      (_) async => ListMyTicketsResponse(
        tickets: [
          buildSummary(id: 'a', title: 'Older ticket', hour: 6),
          buildSummary(
            id: 'b',
            title: 'Newer ticket',
            status: 'resolved',
            hour: 12,
          ),
        ],
      ),
    );

    await pumpList(tester);
    await tester.pumpAndSettle();

    expect(find.text('My tickets'), findsOneWidget);
    expect(find.byType(TicketCard), findsNWidgets(2));
    expect(
      tester.getTopLeft(find.text('Newer ticket')).dy,
      lessThan(tester.getTopLeft(find.text('Older ticket')).dy),
    );
    expect(find.text('Resolved'), findsOneWidget);
    expect(find.text('Open'), findsOneWidget);
  });

  testWidgets('toggles between newest first and oldest first', (tester) async {
    when(
      () => client.listMyTickets(pageToken: any(named: 'pageToken')),
    ).thenAnswer(
      (_) async => ListMyTicketsResponse(
        tickets: [
          buildSummary(id: 'a', title: 'Older ticket', hour: 6),
          buildSummary(id: 'b', title: 'Newer ticket', hour: 12),
        ],
      ),
    );

    await pumpList(tester);
    await tester.pumpAndSettle();
    await tester.tap(find.byTooltip('Show oldest first'));
    await tester.pumpAndSettle();

    expect(
      tester.getTopLeft(find.text('Older ticket')).dy,
      lessThan(tester.getTopLeft(find.text('Newer ticket')).dy),
    );
  });

  testWidgets('shows the empty state with a way to open a ticket', (
    tester,
  ) async {
    when(
      () => client.listMyTickets(pageToken: any(named: 'pageToken')),
    ).thenAnswer((_) async => ListMyTicketsResponse());

    await pumpList(tester);
    await tester.pumpAndSettle();

    expect(find.byType(TicketCard), findsNothing);
    await tester.tap(find.widgetWithText(FilledButton, 'New ticket'));
    await tester.pumpAndSettle();
    expect(find.text('new ticket page'), findsOneWidget);
  });

  testWidgets('shows a skeleton while loading', (tester) async {
    final pending = Completer<ListMyTicketsResponse>();
    when(
      () => client.listMyTickets(pageToken: any(named: 'pageToken')),
    ).thenAnswer((_) => pending.future);

    await pumpList(tester);
    await tester.pump();

    expect(find.byType(TicketSkeleton), findsOneWidget);
    pending.complete(ListMyTicketsResponse());
    await tester.pumpAndSettle();
    expect(find.byType(TicketSkeleton), findsNothing);
  });

  testWidgets('shows an error with a retry that loads the list', (
    tester,
  ) async {
    var failing = true;
    when(
      () => client.listMyTickets(pageToken: any(named: 'pageToken')),
    ).thenAnswer((_) async {
      if (failing) throw Exception('unavailable');
      return ListMyTicketsResponse(tickets: [buildSummary()]);
    });

    await pumpList(tester);
    await tester.pumpAndSettle();
    expect(find.byType(TicketCard), findsNothing);

    failing = false;
    await tester.tap(find.text('Retry'));
    await tester.pumpAndSettle();

    expect(find.byType(TicketCard), findsOneWidget);
  });

  testWidgets('opens the detail page when a card is tapped', (tester) async {
    when(
      () => client.listMyTickets(pageToken: any(named: 'pageToken')),
    ).thenAnswer((_) async => ListMyTicketsResponse(tickets: [buildSummary()]));

    await pumpList(tester);
    await tester.pumpAndSettle();
    await tester.tap(find.byType(TicketCard));
    await tester.pumpAndSettle();

    expect(find.text('detail page'), findsOneWidget);
  });
}
