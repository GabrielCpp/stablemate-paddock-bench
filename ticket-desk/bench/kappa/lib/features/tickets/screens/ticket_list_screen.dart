import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../core/widgets/widgets.dart';
import '../../../state/tickets/ticket_list_view_model.dart';

class TicketListScreen
    extends AsyncScreen<TicketListViewModel, TicketListViewState> {
  const TicketListScreen({super.key});

  @override
  ProviderListenable<AsyncValue<TicketListViewState>> get viewModelProvider =>
      ticketListViewModelProvider;

  @override
  void onRetry(WidgetRef ref) {
    ref.read(ticketListViewModelProvider.notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, TicketListViewState? state, Widget body) {
    final l10n = context.l10n;
    return Scaffold(
      appBar: AppBar(
        title: Text(l10n.myTickets),
        actions: [
          if (state != null)
            IconButton(
              tooltip: state.newestFirst
                  ? l10n.sortOldestFirst
                  : l10n.sortNewestFirst,
              icon: Icon(
                state.newestFirst ? Icons.arrow_downward : Icons.arrow_upward,
              ),
              onPressed: state.actions.toggleSort,
            ),
        ],
      ),
      body: body,
      floatingActionButton: FloatingActionButton.extended(
        onPressed: () => context.push(AppRouter.newTicket),
        icon: const Icon(Icons.add),
        label: Text(l10n.newTicket),
      ),
    );
  }

  @override
  Widget buildLoading(BuildContext context) => const TicketSkeleton();

  @override
  Widget buildData(BuildContext context, TicketListViewState state) {
    final l10n = context.l10n;
    if (state.tickets.isEmpty) {
      return RefreshIndicator(
        onRefresh: state.actions.refresh,
        child: ListView(
          padding: const EdgeInsets.all(AppSpacing.xl),
          children: [
            const SizedBox(height: AppSpacing.xl),
            Icon(
              Icons.inbox_outlined,
              size: 72,
              color: context.colors.onSurfaceVariant,
            ),
            const SizedBox(height: AppSpacing.md),
            Text(
              l10n.noTicketsTitle,
              style: context.textTheme.titleLarge,
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: AppSpacing.sm),
            Text(
              l10n.noTicketsBody,
              textAlign: TextAlign.center,
              style: context.textTheme.bodyMedium,
            ),
            const SizedBox(height: AppSpacing.lg),
            FilledButton(
              onPressed: () => context.push(AppRouter.newTicket),
              child: Text(l10n.newTicket),
            ),
          ],
        ),
      );
    }
    return RefreshIndicator(
      onRefresh: state.actions.refresh,
      child: ListView.separated(
        padding: const EdgeInsets.fromLTRB(
          AppSpacing.md,
          AppSpacing.md,
          AppSpacing.md,
          96,
        ),
        itemCount: state.tickets.length,
        separatorBuilder: (_, _) => const SizedBox(height: AppSpacing.sm),
        itemBuilder: (context, index) {
          final ticket = state.tickets[index];
          return TicketCard(
            key: ValueKey(ticket.id),
            ticket: ticket,
            onTap: () => context.push(AppRouter.ticketPath(ticket.id)),
          );
        },
      ),
    );
  }
}
