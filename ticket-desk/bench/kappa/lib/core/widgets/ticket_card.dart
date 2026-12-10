import 'package:flutter/material.dart';

import '../../api/zeta_api.dart';
import '../config/context_extensions.dart';
import '../config/format.dart';
import '../config/ticket_status.dart';
import '../theme/design_system.dart';
import 'status_chip.dart';

class TicketCard extends StatelessWidget {
  const TicketCard({super.key, required this.ticket, required this.onTap});

  final TicketSummary ticket;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    final status = ticket.statusLabel.isEmpty
        ? stageLabel(l10n, stageOf(ticket.status))
        : ticket.statusLabel;
    return Semantics(
      button: true,
      onTap: onTap,
      label:
          '${ticket.title}, $status, '
          '${categoryLabel(l10n, ticket.category)}',
      child: ExcludeSemantics(
        child: Card(
          child: InkWell(
            borderRadius: AppRadius.cardRadius,
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Row(
                    children: [
                      Expanded(
                        child: Text(
                          ticket.title,
                          style: context.textTheme.titleMedium,
                          maxLines: 2,
                          overflow: TextOverflow.ellipsis,
                        ),
                      ),
                      const SizedBox(width: AppSpacing.sm),
                      StatusChip(
                        status: ticket.status,
                        label: ticket.statusLabel,
                      ),
                    ],
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  Text(
                    '${ticket.id} · ${categoryLabel(l10n, ticket.category)} · '
                    '${formatTimestamp(context, ticket.updatedAt)}',
                    style: context.textTheme.bodySmall?.copyWith(
                      color: context.colors.onSurfaceVariant,
                    ),
                  ),
                  if (ticket.hasSlaDue()) ...[
                    const SizedBox(height: AppSpacing.xs),
                    Text(
                      l10n.slaResolutionDue(
                        formatTimestamp(context, ticket.slaDue),
                      ),
                      style: context.textTheme.bodySmall?.copyWith(
                        color: ticket.slaBreached
                            ? context.colors.error
                            : context.colors.onSurfaceVariant,
                      ),
                    ),
                  ],
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
