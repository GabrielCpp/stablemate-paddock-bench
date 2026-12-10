import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';
import '../notifications/notifications_store.dart';

part 'inbox_view_model.freezed.dart';
part 'inbox_view_model.g.dart';

@freezed
abstract class InboxViewState with _$InboxViewState {
  const factory InboxViewState({
    @Default([]) List<InboxItem> items,
    @Default(0) int unreadCount,
    @Default(true) bool newestFirst,
    required InboxViewActions actions,
  }) = _InboxViewState;
}

class InboxViewActions {
  const InboxViewActions({
    required this.refresh,
    required this.markRead,
    required this.markAllRead,
    required this.toggleSort,
  });

  final Future<void> Function() refresh;
  final Future<void> Function(InboxItem item) markRead;
  final Future<void> Function() markAllRead;
  final void Function() toggleSort;
}

@riverpod
class InboxViewModel extends _$InboxViewModel {
  late final InboxViewActions _actions = InboxViewActions(
    refresh: refresh,
    markRead: markRead,
    markAllRead: markAllRead,
    toggleSort: toggleSort,
  );

  bool _newestFirst = true;

  @override
  Future<InboxViewState> build() async {
    _arrivals;
    return _load();
  }

  int get _arrivals {
    return ref.watch(notificationsStoreProvider.select((s) => s.arrivals));
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  NotificationsStore get _store =>
      ref.read(notificationsStoreProvider.notifier);

  Future<InboxViewState> _load() async {
    final response = await _client.listNotifications();
    _store.setUnreadCount(response.unreadCount);
    return _present(response.items, response.unreadCount);
  }

  InboxViewState _present(List<InboxItem> items, int unreadCount) {
    final sorted = [...items]
      ..sort((a, b) {
        final byTime = a.createdAt.toDateTime().compareTo(
          b.createdAt.toDateTime(),
        );
        return _newestFirst ? -byTime : byTime;
      });
    return InboxViewState(
      items: sorted,
      unreadCount: unreadCount,
      newestFirst: _newestFirst,
      actions: _actions,
    );
  }

  void toggleSort() {
    _newestFirst = !_newestFirst;
    final current = state.value;
    if (current == null) return;
    state = AsyncData(_present(current.items, current.unreadCount));
  }

  Future<void> refresh() async {
    final fresh = await _load();
    if (ref.mounted) state = AsyncData(fresh);
  }

  Future<void> markRead(InboxItem item) async {
    if (item.read) return;
    await _client.markRead([item.id]);
    await refresh();
  }

  Future<void> markAllRead() async {
    await _client.markAllRead();
    await refresh();
  }
}
