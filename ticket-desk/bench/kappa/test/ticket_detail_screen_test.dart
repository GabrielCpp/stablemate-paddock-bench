import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/api/zeta_api.dart';
import 'package:kappa/features/tickets/screens/ticket_detail_screen.dart';
import 'package:kappa/features/tickets/widgets/widgets.dart';
import 'package:mocktail/mocktail.dart';

import 'support/harness.dart';

void main() {
  late FakeGatewayClient client;

  setUpAll(() {
    registerFallbackValue(AddCommentRequest());
  });

  setUp(() {
    client = FakeGatewayClient();
  });

  Future<void> pumpDetail(WidgetTester tester) {
    return pumpScreen(
      tester,
      screen: const TicketDetailScreen(ticketId: 'ticket-1'),
      client: client,
    );
  }

  testWidgets('shows the ticket, its SLA and its thread in order', (
    tester,
  ) async {
    when(() => client.getTicketDetail('ticket-1')).thenAnswer(
      (_) async => GetTicketDetailResponse(
        ticket: buildSummary(status: 'pending_customer'),
        description: 'Black screen after the latest update.',
        assigneeName: 'Alex Agent',
        sla: SlaInfo(resolutionDue: at(17)),
        canComment: true,
        comments: [
          buildComment(id: 'c1', hour: 11),
          buildComment(id: 'c2', body: 'A USB-C dock', mine: true, hour: 13),
        ],
      ),
    );

    await pumpDetail(tester);
    await tester.pumpAndSettle();

    expect(find.text('Laptop will not boot'), findsOneWidget);
    expect(find.text('Waiting on you'), findsOneWidget);
    expect(find.text('Assigned to Alex Agent'), findsOneWidget);
    expect(find.textContaining('Resolution by'), findsOneWidget);
    expect(find.byType(CommentTile), findsNWidgets(2));
    expect(
      tester.getTopLeft(find.text('Which dock model do you have?')).dy,
      lessThan(tester.getTopLeft(find.text('A USB-C dock')).dy),
    );
    expect(find.byType(CommentComposer), findsOneWidget);
    expect(find.text('Reopen ticket'), findsNothing);
  });

  testWidgets('offers reopen only when the gateway allows it', (tester) async {
    var reopened = false;
    when(() => client.getTicketDetail('ticket-1')).thenAnswer(
      (_) async => GetTicketDetailResponse(
        ticket: buildSummary(status: reopened ? 'in_progress' : 'resolved'),
        canReopen: !reopened,
        canComment: reopened,
      ),
    );
    when(() => client.reopenTicket('ticket-1')).thenAnswer((_) async {
      reopened = true;
      return buildSummary(status: 'in_progress');
    });

    await pumpDetail(tester);
    await tester.pumpAndSettle();
    expect(find.text('Reopen ticket'), findsOneWidget);
    expect(find.byType(CommentComposer), findsNothing);

    await tester.tap(find.text('Reopen ticket'));
    await tester.pumpAndSettle();

    verify(() => client.reopenTicket('ticket-1')).called(1);
    expect(find.text('Reopen ticket'), findsNothing);
    expect(find.text('In progress'), findsOneWidget);
    expect(find.byType(CommentComposer), findsOneWidget);
  });

  testWidgets('sends a reply and shows it in the thread', (tester) async {
    final comments = <TicketComment>[];
    when(() => client.getTicketDetail('ticket-1')).thenAnswer(
      (_) async => GetTicketDetailResponse(
        ticket: buildSummary(status: 'in_progress'),
        canComment: true,
        comments: comments,
      ),
    );
    when(() => client.addComment(any())).thenAnswer((_) async {
      final comment = buildComment(body: 'It is a Dell dock', mine: true);
      comments.add(comment);
      return comment;
    });

    await pumpDetail(tester);
    await tester.pumpAndSettle();
    await tester.enterText(find.byType(TextField), 'It is a Dell dock');
    await tester.pump();
    await tester.tap(find.byTooltip('Send reply'));
    await tester.pumpAndSettle();

    final sent =
        verify(() => client.addComment(captureAny())).captured.single
            as AddCommentRequest;
    expect(sent.ticketId, 'ticket-1');
    expect(sent.body, 'It is a Dell dock');
    expect(find.byType(CommentTile), findsOneWidget);
  });

  testWidgets('shows an error with a retry when the load fails', (
    tester,
  ) async {
    var failing = true;
    when(() => client.getTicketDetail('ticket-1')).thenAnswer((_) async {
      if (failing) throw Exception('unavailable');
      return GetTicketDetailResponse(ticket: buildSummary());
    });

    await pumpDetail(tester);
    await tester.pumpAndSettle();
    expect(find.text('Laptop will not boot'), findsNothing);

    failing = false;
    await tester.tap(find.text('Retry'));
    await tester.pumpAndSettle();

    expect(find.text('Laptop will not boot'), findsOneWidget);
  });
}
