import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';

part 'article_view_model.freezed.dart';
part 'article_view_model.g.dart';

@freezed
abstract class ArticleViewState with _$ArticleViewState {
  const factory ArticleViewState({
    required Article article,
    @Default(false) bool rated,
    required ArticleViewActions actions,
  }) = _ArticleViewState;
}

class ArticleViewActions {
  const ArticleViewActions({required this.rate, required this.refresh});

  final Future<void> Function({required bool helpful}) rate;
  final Future<void> Function() refresh;
}

@riverpod
class ArticleViewModel extends _$ArticleViewModel {
  late final ArticleViewActions _actions = ArticleViewActions(
    rate: rate,
    refresh: refresh,
  );

  @override
  Future<ArticleViewState> build(String articleId) async {
    final article = await _client.getArticle(articleId);
    return ArticleViewState(article: article, actions: _actions);
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  Future<void> refresh() async {
    final article = await _client.getArticle(articleId);
    if (ref.mounted) {
      state = AsyncData(ArticleViewState(article: article, actions: _actions));
    }
  }

  Future<void> rate({required bool helpful}) async {
    final article = await _client.rateArticle(articleId, helpful: helpful);
    if (ref.mounted) {
      state = AsyncData(
        ArticleViewState(article: article, rated: true, actions: _actions),
      );
    }
  }
}
