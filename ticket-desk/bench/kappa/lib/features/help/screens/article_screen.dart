import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';

import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../state/help/article_view_model.dart';

class ArticleScreen extends AsyncScreen<ArticleViewModel, ArticleViewState> {
  const ArticleScreen({super.key, required this.articleId});

  final String articleId;

  @override
  ProviderListenable<AsyncValue<ArticleViewState>> get viewModelProvider =>
      articleViewModelProvider(articleId);

  @override
  void onRetry(WidgetRef ref) {
    ref.read(articleViewModelProvider(articleId).notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, ArticleViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(title: Text(context.l10n.articleTitle)),
      body: body,
    );
  }

  Future<void> _rate(
    BuildContext context,
    ArticleViewState state, {
    required bool helpful,
  }) async {
    final messenger = ScaffoldMessenger.of(context);
    final l10n = context.l10n;
    try {
      await state.actions.rate(helpful: helpful);
      messenger.showSnackBar(SnackBar(content: Text(l10n.ratingThanks)));
    } on Exception catch (error) {
      messenger.showSnackBar(
        SnackBar(content: Text(l10n.actionFailed(error.toString()))),
      );
    }
  }

  @override
  Widget buildData(BuildContext context, ArticleViewState state) {
    final l10n = context.l10n;
    final article = state.article;
    return ListView(
      padding: const EdgeInsets.all(AppSpacing.md),
      children: [
        Semantics(
          header: true,
          child: Text(article.title, style: context.textTheme.headlineSmall),
        ),
        const SizedBox(height: AppSpacing.md),
        SelectableText(article.body, style: context.textTheme.bodyLarge),
        const SizedBox(height: AppSpacing.lg),
        Text(
          l10n.helpfulCount('${article.helpful}'),
          style: context.textTheme.bodySmall,
        ),
        const SizedBox(height: AppSpacing.sm),
        Text(l10n.articleHelpfulQuestion, style: context.textTheme.titleSmall),
        const SizedBox(height: AppSpacing.sm),
        Row(
          children: [
            Expanded(
              child: OutlinedButton.icon(
                onPressed: state.rated
                    ? null
                    : () => _rate(context, state, helpful: true),
                icon: const Icon(Icons.thumb_up_outlined),
                label: Text(l10n.yes),
              ),
            ),
            const SizedBox(width: AppSpacing.sm),
            Expanded(
              child: OutlinedButton.icon(
                onPressed: state.rated
                    ? null
                    : () => _rate(context, state, helpful: false),
                icon: const Icon(Icons.thumb_down_outlined),
                label: Text(l10n.no),
              ),
            ),
          ],
        ),
      ],
    );
  }
}
