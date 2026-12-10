import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';
import '../notifications/notifications_store.dart';

part 'home_view_model.freezed.dart';
part 'home_view_model.g.dart';

@freezed
abstract class HomeViewState with _$HomeViewState {
  const factory HomeViewState({
    required GetHomeResponse home,
    required HomeViewActions actions,
  }) = _HomeViewState;
}

class HomeViewActions {
  const HomeViewActions({required this.refresh});

  final Future<void> Function() refresh;
}

@riverpod
class HomeViewModel extends _$HomeViewModel {
  late final HomeViewActions _actions = HomeViewActions(refresh: refresh);

  @override
  Future<HomeViewState> build() async {
    _arrivals;
    final home = await _client.getHome();
    return HomeViewState(home: home, actions: _actions);
  }

  int get _arrivals {
    return ref.watch(notificationsStoreProvider.select((s) => s.arrivals));
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  Future<void> refresh() async {
    final home = await _client.getHome();
    if (ref.mounted) {
      state = AsyncData(HomeViewState(home: home, actions: _actions));
    }
  }
}
