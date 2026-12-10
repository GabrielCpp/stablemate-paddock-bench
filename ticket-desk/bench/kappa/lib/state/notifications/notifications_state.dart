import 'package:freezed_annotation/freezed_annotation.dart';

import '../../api/zeta_api.dart' as api;

part 'notifications_state.freezed.dart';

@freezed
abstract class NotificationsState with _$NotificationsState {
  const factory NotificationsState({
    @Default([]) List<api.InboxItem> banners,
    @Default([]) List<api.InboxItem> arrived,
    @Default(0) int arrivals,
    @Default(0) int unreadCount,
  }) = _NotificationsState;
}
