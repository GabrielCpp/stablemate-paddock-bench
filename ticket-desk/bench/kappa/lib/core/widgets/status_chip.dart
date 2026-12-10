import 'package:flutter/material.dart';

import '../config/context_extensions.dart';
import '../config/ticket_status.dart';
import '../theme/design_system.dart';

class StatusChip extends StatelessWidget {
  const StatusChip({super.key, required this.status, this.label = ''});

  final String status;
  final String label;

  @override
  Widget build(BuildContext context) {
    final stage = stageOf(status);
    final (background, foreground) = statusColors(context.colors, stage);
    return Container(
      padding: const EdgeInsets.symmetric(
        horizontal: AppSpacing.sm,
        vertical: AppSpacing.xs,
      ),
      decoration: BoxDecoration(
        color: background,
        borderRadius: AppRadius.chipRadius,
      ),
      child: Text(
        label.isEmpty ? stageLabel(context.l10n, stage) : label,
        style: context.textTheme.labelMedium?.copyWith(color: foreground),
      ),
    );
  }
}

(Color, Color) statusColors(ColorScheme scheme, TicketStage stage) {
  return switch (stage) {
    TicketStage.open ||
    TicketStage.triaged => (scheme.primaryContainer, scheme.onPrimaryContainer),
    TicketStage.inProgress => (
      scheme.tertiaryContainer,
      scheme.onTertiaryContainer,
    ),
    TicketStage.waitingOnCustomer => (
      scheme.errorContainer,
      scheme.onErrorContainer,
    ),
    TicketStage.resolved => (
      scheme.secondaryContainer,
      scheme.onSecondaryContainer,
    ),
    TicketStage.closed || TicketStage.cancelled || TicketStage.unknown => (
      scheme.surfaceContainerHighest,
      scheme.onSurfaceVariant,
    ),
  };
}
