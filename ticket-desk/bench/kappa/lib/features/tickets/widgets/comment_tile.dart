import 'package:flutter/material.dart';

import '../../../api/zeta_api.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/config/format.dart';
import '../../../core/theme/design_system.dart';

class CommentTile extends StatelessWidget {
  const CommentTile({super.key, required this.comment});

  final TicketComment comment;

  @override
  Widget build(BuildContext context) {
    final isOwn = comment.mine;
    final author = isOwn ? context.l10n.you : comment.authorName;
    final background = isOwn
        ? context.colors.primaryContainer
        : context.colors.surfaceContainerHigh;
    final foreground = isOwn
        ? context.colors.onPrimaryContainer
        : context.colors.onSurface;
    return MergeSemantics(
      child: Align(
        alignment: isOwn ? Alignment.centerRight : Alignment.centerLeft,
        child: ConstrainedBox(
          constraints: BoxConstraints(
            maxWidth: MediaQuery.sizeOf(context).width * 0.85,
          ),
          child: Container(
            padding: const EdgeInsets.all(AppSpacing.md),
            decoration: BoxDecoration(
              color: background,
              borderRadius: AppRadius.cardRadius,
            ),
            child: Column(
              crossAxisAlignment: CrossAxisAlignment.start,
              children: [
                Text(
                  '$author · ${formatTimestamp(context, comment.createdAt)}',
                  style: context.textTheme.labelSmall?.copyWith(
                    color: foreground,
                  ),
                ),
                const SizedBox(height: AppSpacing.xs),
                Text(
                  comment.body,
                  style: context.textTheme.bodyMedium?.copyWith(
                    color: foreground,
                  ),
                ),
              ],
            ),
          ),
        ),
      ),
    );
  }
}
