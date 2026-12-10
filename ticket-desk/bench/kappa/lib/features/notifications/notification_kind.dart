import '../../l10n/generated/app_localizations.dart';

const List<String> notificationKinds = [
  'ticket.assigned',
  'ticket.status',
  'ticket.comment',
  'ticket.mention',
  'sla.breach_warning',
  'sla.breached',
  'asset.assigned',
  'report.ready',
];

String kindLabel(AppLocalizations l10n, String kind) {
  return switch (kind) {
    'ticket.assigned' => l10n.kindTicketAssigned,
    'ticket.status' => l10n.kindTicketStatus,
    'ticket.comment' => l10n.kindTicketComment,
    'ticket.mention' => l10n.kindTicketMention,
    'sla.breach_warning' => l10n.kindSlaBreachWarning,
    'sla.breached' => l10n.kindSlaBreached,
    'asset.assigned' => l10n.kindAssetAssigned,
    'report.ready' => l10n.kindReportReady,
    _ => l10n.kindOther,
  };
}
