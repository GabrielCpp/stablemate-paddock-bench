import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart' as api;
import 'notifications_store.dart';

part 'notification_banner_view_model.freezed.dart';
part 'notification_banner_view_model.g.dart';

@freezed
abstract class NotificationBannerViewState with _$NotificationBannerViewState {
  const factory NotificationBannerViewState({
    api.InboxItem? current,
    required NotificationBannerViewActions actions,
  }) = _NotificationBannerViewState;
}

class NotificationBannerViewActions {
  const NotificationBannerViewActions({required this.dismiss});

  final void Function() dismiss;
}

@riverpod
class NotificationBannerViewModel extends _$NotificationBannerViewModel {
  late final NotificationBannerViewActions _actions =
      NotificationBannerViewActions(dismiss: dismiss);

  @override
  NotificationBannerViewState build() {
    return NotificationBannerViewState(current: _current, actions: _actions);
  }

  api.InboxItem? get _current {
    return ref.watch(
      notificationsStoreProvider.select(
        (state) => state.banners.isEmpty ? null : state.banners.first,
      ),
    );
  }

  NotificationsStore get _notificationsStore {
    return ref.read(notificationsStoreProvider.notifier);
  }

  void dismiss() => _notificationsStore.dismissBanner();
}
