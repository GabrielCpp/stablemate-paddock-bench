import 'dart:async';

import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';

part 'help_view_model.freezed.dart';
part 'help_view_model.g.dart';

const Duration searchDelay = Duration(milliseconds: 350);

@freezed
abstract class HelpViewState with _$HelpViewState {
  const factory HelpViewState({
    @Default('') String query,
    @Default([]) List<ArticleSummary> articles,
    @Default(false) bool isSearching,
    required HelpViewActions actions,
  }) = _HelpViewState;
}

class HelpViewActions {
  const HelpViewActions({required this.search, required this.refresh});

  final void Function(String query) search;
  final Future<void> Function() refresh;
}

@riverpod
class HelpViewModel extends _$HelpViewModel {
  Timer? _timer;

  late final HelpViewActions _actions = HelpViewActions(
    search: search,
    refresh: refresh,
  );

  @override
  Future<HelpViewState> build() async {
    ref.onDispose(() => _timer?.cancel());
    final response = await _client.searchKnowledge('');
    return HelpViewState(articles: response.articles, actions: _actions);
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  void search(String query) {
    _timer?.cancel();
    final current = state.value;
    if (current == null) return;
    state = AsyncData(current.copyWith(query: query, isSearching: true));
    _timer = Timer(searchDelay, () => _run(query));
  }

  Future<void> refresh() => _run(state.value?.query ?? '');

  Future<void> _run(String query) async {
    try {
      final response = await _client.searchKnowledge(query.trim());
      final current = state.value;
      if (!ref.mounted || current == null || current.query != query) return;
      state = AsyncData(
        current.copyWith(articles: response.articles, isSearching: false),
      );
    } on Exception catch (error, stack) {
      if (ref.mounted) state = AsyncError(error, stack);
    }
  }
}
