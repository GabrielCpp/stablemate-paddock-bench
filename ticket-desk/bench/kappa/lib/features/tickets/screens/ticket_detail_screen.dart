import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';

import '../../../api/zeta_api.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/config/format.dart';
import '../../../core/config/ticket_status.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../core/widgets/widgets.dart';
import '../../../state/tickets/ticket_detail_view_model.dart';
import '../widgets/widgets.dart';

class TicketDetailScreen
    extends AsyncScreen<TicketDetailViewModel, TicketDetailViewState> {
  const TicketDetailScreen({super.key, required this.ticketId});

  final String ticketId;

  @override
  ProviderListenable<AsyncValue<TicketDetailViewState>> get viewModelProvider =>
      ticketDetailViewModelProvider(ticketId);

  @override
  void onRetry(WidgetRef ref) {
    ref.read(ticketDetailViewModelProvider(ticketId).notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, TicketDetailViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(title: Text(context.l10n.ticketDetail)),
      body: body,
    );
  }

  @override
  Widget buildLoading(BuildContext context) => const TicketSkeleton(count: 2);

  @override
  Widget buildData(BuildContext context, TicketDetailViewState state) {
    final l10n = context.l10n;
    final detail = state.detail;
    final ticket = detail.ticket;
    final actions = state.actions;
    return Column(
      children: [
        Expanded(
          child: RefreshIndicator(
            onRefresh: actions.refresh,
            child: ListView(
              padding: const EdgeInsets.all(AppSpacing.md),
              children: [
                Semantics(
                  header: true,
                  child: Text(
                    ticket.title,
                    style: context.textTheme.headlineSmall,
                  ),
                ),
                const SizedBox(height: AppSpacing.sm),
                Wrap(
                  spacing: AppSpacing.sm,
                  runSpacing: AppSpacing.xs,
                  crossAxisAlignment: WrapCrossAlignment.center,
                  children: [
                    StatusChip(
                      status: ticket.status,
                      label: ticket.statusLabel,
                    ),
                    Text(
                      categoryLabel(l10n, ticket.category),
                      style: context.textTheme.labelLarge,
                    ),
                    Text(
                      ticket.id,
                      style: context.textTheme.labelLarge?.copyWith(
                        color: context.colors.onSurfaceVariant,
                      ),
                    ),
                  ],
                ),
                const SizedBox(height: AppSpacing.sm),
                Text(
                  detail.assigneeName.isEmpty
                      ? l10n.unassigned
                      : l10n.assignedTo(detail.assigneeName),
                  style: context.textTheme.bodySmall?.copyWith(
                    color: context.colors.onSurfaceVariant,
                  ),
                ),
                const SizedBox(height: AppSpacing.md),
                Text(detail.description, style: context.textTheme.bodyLarge),
                _SlaBlock(sla: detail.sla),
                if (detail.assets.isNotEmpty) ...[
                  const SizedBox(height: AppSpacing.md),
                  Semantics(
                    header: true,
                    child: Text(
                      l10n.devicesHeading,
                      style: context.textTheme.titleMedium,
                    ),
                  ),
                  for (final AssetCard asset in detail.assets)
                    ListTile(
                      dense: true,
                      contentPadding: EdgeInsets.zero,
                      leading: const Icon(Icons.devices_outlined),
                      title: Text(asset.model),
                      subtitle: Text(asset.tag),
                    ),
                ],
                const SizedBox(height: AppSpacing.md),
                Semantics(
                  header: true,
                  child: Text(
                    l10n.attachmentsHeading,
                    style: context.textTheme.titleMedium,
                  ),
                ),
                if (detail.attachments.isEmpty)
                  Text(l10n.noAttachments, style: context.textTheme.bodyMedium)
                else
                  for (final AttachmentInfo attachment in detail.attachments)
                    AttachmentTile(
                      key: ValueKey(attachment.id),
                      attachment: attachment,
                      onOpen: () => actions.openAttachment(attachment.id),
                    ),
                if (detail.canReopen) ...[
                  const SizedBox(height: AppSpacing.md),
                  ReopenButton(onReopen: actions.reopen),
                ],
                const SizedBox(height: AppSpacing.lg),
                Semantics(
                  header: true,
                  child: Text(
                    l10n.comments,
                    style: context.textTheme.titleMedium,
                  ),
                ),
                const SizedBox(height: AppSpacing.sm),
                if (detail.comments.isEmpty)
                  Text(l10n.noComments, style: context.textTheme.bodyMedium)
                else
                  for (final TicketComment comment in detail.comments) ...[
                    CommentTile(key: ValueKey(comment.id), comment: comment),
                    const SizedBox(height: AppSpacing.sm),
                  ],
              ],
            ),
          ),
        ),
        if (detail.canComment) CommentComposer(onSend: actions.sendComment),
      ],
    );
  }
}

class _SlaBlock extends StatelessWidget {
  const _SlaBlock({required this.sla});

  final SlaInfo sla;

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    final rows = <Widget>[
      if (sla.hasResponseDue())
        _row(
          context,
          l10n.slaResponseDue(formatTimestamp(context, sla.responseDue)),
          sla.responseBreached,
        ),
      if (sla.hasResolutionDue())
        _row(
          context,
          l10n.slaResolutionDue(formatTimestamp(context, sla.resolutionDue)),
          sla.resolutionBreached,
        ),
      if (sla.paused) _row(context, l10n.slaPaused, false),
    ];
    if (rows.isEmpty) return const SizedBox.shrink();
    return Padding(
      padding: const EdgeInsets.only(top: AppSpacing.md),
      child: Column(
        crossAxisAlignment: CrossAxisAlignment.start,
        children: [
          Semantics(
            header: true,
            child: Text(l10n.slaHeading, style: context.textTheme.titleMedium),
          ),
          ...rows,
        ],
      ),
    );
  }

  Widget _row(BuildContext context, String text, bool breached) {
    return Padding(
      padding: const EdgeInsets.only(top: AppSpacing.xs),
      child: Text(
        breached ? '$text (${context.l10n.slaBreached})' : text,
        style: context.textTheme.bodyMedium?.copyWith(
          color: breached ? context.colors.error : null,
        ),
      ),
    );
  }
}
