import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../notifications/notifications_store.dart';

part 'shell_view_model.freezed.dart';
part 'shell_view_model.g.dart';

@freezed
abstract class ShellViewState with _$ShellViewState {
  const factory ShellViewState({@Default(0) int unreadCount}) = _ShellViewState;
}

@riverpod
class ShellViewModel extends _$ShellViewModel {
  @override
  ShellViewState build() => ShellViewState(unreadCount: _unreadCount);

  int get _unreadCount {
    return ref.watch(notificationsStoreProvider.select((s) => s.unreadCount));
  }
}
