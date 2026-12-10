import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../core/widgets/widgets.dart';
import '../../../state/help/help_view_model.dart';

class HelpScreen extends AsyncScreen<HelpViewModel, HelpViewState> {
  const HelpScreen({super.key});

  @override
  ProviderListenable<AsyncValue<HelpViewState>> get viewModelProvider =>
      helpViewModelProvider;

  @override
  void onRetry(WidgetRef ref) {
    ref.read(helpViewModelProvider.notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, HelpViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(title: Text(context.l10n.helpTitle)),
      body: body,
    );
  }

  @override
  Widget buildData(BuildContext context, HelpViewState state) {
    final l10n = context.l10n;
    return Column(
      children: [
        Padding(
          padding: const EdgeInsets.all(AppSpacing.md),
          child: TextField(
            textInputAction: TextInputAction.search,
            onChanged: state.actions.search,
            decoration: InputDecoration(
              labelText: l10n.searchHint,
              prefixIcon: const Icon(Icons.search),
            ),
          ),
        ),
        if (state.isSearching) const LinearProgressIndicator(),
        Expanded(
          child: state.articles.isEmpty
              ? Center(child: Text(l10n.noArticles))
              : RefreshIndicator(
                  onRefresh: state.actions.refresh,
                  child: ListView(
                    children: [
                      for (final article in state.articles)
                        ArticleTile(
                          key: ValueKey(article.id),
                          article: article,
                          onTap: () =>
                              context.push(AppRouter.articlePath(article.id)),
                        ),
                    ],
                  ),
                ),
        ),
      ],
    );
  }
}
