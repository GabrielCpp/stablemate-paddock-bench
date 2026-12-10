import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/config/format.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../state/inbox/inbox_view_model.dart';

class InboxScreen extends AsyncScreen<InboxViewModel, InboxViewState> {
  const InboxScreen({super.key});

  @override
  ProviderListenable<AsyncValue<InboxViewState>> get viewModelProvider =>
      inboxViewModelProvider;

  @override
  void onRetry(WidgetRef ref) {
    ref.read(inboxViewModelProvider.notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, InboxViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(
        title: Text(context.l10n.inboxTitle),
        actions: [
          if (state != null)
            IconButton(
              tooltip: state.newestFirst
                  ? context.l10n.sortOldestFirst
                  : context.l10n.sortNewestFirst,
              icon: Icon(
                state.newestFirst ? Icons.arrow_downward : Icons.arrow_upward,
              ),
              onPressed: state.actions.toggleSort,
            ),
          if (state != null && state.unreadCount > 0)
            TextButton(
              onPressed: state.actions.markAllRead,
              child: Text(context.l10n.markAllRead),
            ),
        ],
      ),
      body: body,
    );
  }

  @override
  Widget buildData(BuildContext context, InboxViewState state) {
    if (state.items.isEmpty) {
      return Center(child: Text(context.l10n.noNotifications));
    }
    return RefreshIndicator(
      onRefresh: state.actions.refresh,
      child: ListView.separated(
        itemCount: state.items.length,
        separatorBuilder: (_, _) => const Divider(height: 1),
        itemBuilder: (context, index) {
          final item = state.items[index];
          return ListTile(
            key: ValueKey(item.id),
            leading: Icon(
              item.read ? Icons.notifications_none : Icons.notifications_active,
              color: item.read ? null : context.colors.primary,
            ),
            title: Text(
              item.title,
              style: item.read
                  ? null
                  : const TextStyle(fontWeight: FontWeight.bold),
            ),
            subtitle: Text(
              '${item.body}\n${formatTimestamp(context, item.createdAt)}',
            ),
            isThreeLine: true,
            contentPadding: const EdgeInsets.symmetric(
              horizontal: AppSpacing.md,
              vertical: AppSpacing.xs,
            ),
            onTap: () async {
              final router = GoRouter.of(context);
              await state.actions.markRead(item);
              if (item.ticketId.isNotEmpty) {
                router.push(AppRouter.ticketPath(item.ticketId));
              }
            },
          );
        },
      ),
    );
  }
}
