import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/core/config/ticket_status.dart';
import 'package:kappa/l10n/generated/app_localizations_en.dart';

void main() {
  final l10n = AppLocalizationsEn();

  const wire = {
    'open': TicketStage.open,
    'triaged': TicketStage.triaged,
    'in_progress': TicketStage.inProgress,
    'pending_customer': TicketStage.waitingOnCustomer,
    'resolved': TicketStage.resolved,
    'closed': TicketStage.closed,
    'cancelled': TicketStage.cancelled,
  };

  group('stageOf', () {
    test('maps every gateway status to its stage', () {
      wire.forEach((status, stage) => expect(stageOf(status), stage));
    });

    test('treats an empty or new status as unknown', () {
      expect(stageOf(''), TicketStage.unknown);
      expect(stageOf('on_hold'), TicketStage.unknown);
    });

    test('gives each known stage its own label', () {
      final labels = wire.values.map((stage) => stageLabel(l10n, stage));
      expect(labels.toSet(), hasLength(wire.length));
      expect(labels, isNot(contains(l10n.statusUnknown)));
      expect(stageLabel(l10n, TicketStage.unknown), l10n.statusUnknown);
    });
  });

  group('stage rules', () {
    test('only pending_customer needs the customer', () {
      final needing = TicketStage.values.where((s) => s.needsCustomer);
      expect(needing, [TicketStage.waitingOnCustomer]);
    });

    test('closed and cancelled are finished', () {
      final finished = TicketStage.values.where((s) => s.isFinished);
      expect(finished, [TicketStage.closed, TicketStage.cancelled]);
    });
  });

  group('categoryLabel', () {
    test('labels each category and falls back for an unknown one', () {
      expect(categoryLabel(l10n, 'access'), 'Access');
      expect(categoryLabel(l10n, ''), l10n.categoryUnknown);
    });
  });
}
