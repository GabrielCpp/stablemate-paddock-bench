import '../../l10n/generated/app_localizations.dart';

enum TicketStage {
  open,
  triaged,
  inProgress,
  waitingOnCustomer,
  resolved,
  closed,
  cancelled,
  unknown,
}

TicketStage stageOf(String status) {
  return switch (status) {
    'open' => TicketStage.open,
    'triaged' => TicketStage.triaged,
    'in_progress' => TicketStage.inProgress,
    'pending_customer' => TicketStage.waitingOnCustomer,
    'resolved' => TicketStage.resolved,
    'closed' => TicketStage.closed,
    'cancelled' => TicketStage.cancelled,
    _ => TicketStage.unknown,
  };
}

extension TicketStageRules on TicketStage {
  bool get needsCustomer => this == TicketStage.waitingOnCustomer;

  bool get isFinished =>
      this == TicketStage.closed || this == TicketStage.cancelled;
}

String stageLabel(AppLocalizations l10n, TicketStage stage) {
  return switch (stage) {
    TicketStage.open => l10n.statusOpen,
    TicketStage.triaged => l10n.statusTriaged,
    TicketStage.inProgress => l10n.statusInProgress,
    TicketStage.waitingOnCustomer => l10n.statusWaitingOnCustomer,
    TicketStage.resolved => l10n.statusResolved,
    TicketStage.closed => l10n.statusClosed,
    TicketStage.cancelled => l10n.statusCancelled,
    TicketStage.unknown => l10n.statusUnknown,
  };
}

String categoryLabel(AppLocalizations l10n, String category) {
  return switch (category) {
    'hardware' => l10n.categoryHardware,
    'software' => l10n.categorySoftware,
    'access' => l10n.categoryAccess,
    'network' => l10n.categoryNetwork,
    'other' => l10n.categoryOther,
    _ => l10n.categoryUnknown,
  };
}

const List<String> selectableCategories = [
  'hardware',
  'software',
  'access',
  'network',
  'other',
];
