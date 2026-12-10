import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../core/widgets/widgets.dart';
import '../../../state/home/home_view_model.dart';

class HomeScreen extends AsyncScreen<HomeViewModel, HomeViewState> {
  const HomeScreen({super.key});

  @override
  ProviderListenable<AsyncValue<HomeViewState>> get viewModelProvider =>
      homeViewModelProvider;

  @override
  void onRetry(WidgetRef ref) {
    ref.read(homeViewModelProvider.notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, HomeViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(
        title: Text(context.l10n.appTitle),
        actions: [
          IconButton(
            tooltip: context.l10n.settingsTitle,
            icon: const Icon(Icons.settings_outlined),
            onPressed: () => context.push(AppRouter.settings),
          ),
        ],
      ),
      body: body,
    );
  }

  @override
  Widget buildLoading(BuildContext context) => const TicketSkeleton(count: 3);

  @override
  Widget buildData(BuildContext context, HomeViewState state) {
    final l10n = context.l10n;
    final home = state.home;
    return RefreshIndicator(
      onRefresh: state.actions.refresh,
      child: ListView(
        padding: const EdgeInsets.all(AppSpacing.md),
        children: [
          Semantics(
            header: true,
            child: Text(
              l10n.homeGreeting(home.displayName),
              style: context.textTheme.headlineSmall,
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          Row(
            children: [
              Expanded(
                child: _CountCard(
                  key: const ValueKey('count-open'),
                  label: l10n.homeOpenTickets,
                  value: home.openTickets.length,
                  onTap: () => context.go(AppRouter.tickets),
                ),
              ),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: _CountCard(
                  key: const ValueKey('count-unread'),
                  label: l10n.homeUnread,
                  value: home.unreadCount,
                  onTap: () => context.go(AppRouter.inbox),
                ),
              ),
              const SizedBox(width: AppSpacing.sm),
              Expanded(
                child: _CountCard(
                  key: const ValueKey('count-devices'),
                  label: l10n.homeDevices,
                  value: home.assetCount,
                  onTap: () => context.go(AppRouter.devices),
                ),
              ),
            ],
          ),
          const SizedBox(height: AppSpacing.lg),
          Semantics(
            header: true,
            child: Text(
              l10n.homeOpenTickets,
              style: context.textTheme.titleMedium,
            ),
          ),
          const SizedBox(height: AppSpacing.sm),
          if (home.openTickets.isEmpty)
            Text(l10n.homeNoOpenTickets, style: context.textTheme.bodyMedium)
          else
            for (final ticket in home.openTickets) ...[
              TicketCard(
                key: ValueKey(ticket.id),
                ticket: ticket,
                onTap: () => context.push(AppRouter.ticketPath(ticket.id)),
              ),
              const SizedBox(height: AppSpacing.sm),
            ],
          const SizedBox(height: AppSpacing.md),
          Semantics(
            header: true,
            child: Text(
              l10n.homeNewestArticles,
              style: context.textTheme.titleMedium,
            ),
          ),
          for (final article in home.newestArticles)
            ArticleTile(
              key: ValueKey(article.id),
              article: article,
              onTap: () => context.push(AppRouter.articlePath(article.id)),
            ),
        ],
      ),
    );
  }
}

class _CountCard extends StatelessWidget {
  const _CountCard({
    super.key,
    required this.label,
    required this.value,
    required this.onTap,
  });

  final String label;
  final int value;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return Semantics(
      button: true,
      label: '$label: $value',
      child: ExcludeSemantics(
        child: Card(
          child: InkWell(
            borderRadius: AppRadius.cardRadius,
            onTap: onTap,
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Column(
                children: [
                  Text('$value', style: context.textTheme.headlineMedium),
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    label,
                    textAlign: TextAlign.center,
                    style: context.textTheme.labelMedium,
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
