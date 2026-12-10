import 'dart:async';
import 'dart:math';

import 'package:flutter/widgets.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart' as api;
import '../../core/http/http_providers.dart';
import '../../core/theme/design_system.dart';
import '../auth/auth_store.dart';
import 'notifications_state.dart';

part 'notifications_store.g.dart';

@Riverpod(keepAlive: true)
class NotificationsStore extends _$NotificationsStore
    with WidgetsBindingObserver {
  static const Duration pollEvery = Duration(seconds: 30);

  Timer? _pollTimer;
  Timer? _bannerTimer;
  bool _registered = false;
  bool _polling = false;
  DateTime? _lastSeen;
  final Set<String> _seen = {};

  @override
  NotificationsState build() {
    final signedIn = ref.watch(authStoreProvider) != null;
    _lastSeen = null;
    _seen.clear();
    _registered = false;
    WidgetsBinding.instance.addObserver(this);
    ref.onDispose(() {
      WidgetsBinding.instance.removeObserver(this);
      _stopPolling();
      _bannerTimer?.cancel();
    });
    if (signedIn && _inForeground) {
      Future.microtask(_startPolling);
    }
    return const NotificationsState();
  }

  bool get _inForeground {
    final lifecycle = WidgetsBinding.instance.lifecycleState;
    return lifecycle == null || lifecycle == AppLifecycleState.resumed;
  }

  @override
  void didChangeAppLifecycleState(AppLifecycleState state) {
    if (ref.read(authStoreProvider) == null) return;
    if (state == AppLifecycleState.resumed) {
      _startPolling();
    } else {
      _stopPolling();
    }
  }

  void _startPolling() {
    if (!ref.mounted) return;
    _pollTimer?.cancel();
    _pollTimer = Timer.periodic(pollEvery, (_) => poll());
    unawaited(poll());
    unawaited(_register());
  }

  void _stopPolling() {
    _pollTimer?.cancel();
    _pollTimer = null;
  }

  Future<void> poll() async {
    if (_polling || !ref.mounted || ref.read(authStoreProvider) == null) {
      return;
    }
    _polling = true;
    try {
      final response = await ref
          .read(gatewayClientProvider)
          .listNotifications(pageSize: 20);
      if (ref.mounted) _apply(response);
    } on Exception {
      return;
    } finally {
      _polling = false;
    }
  }

  void _apply(api.ListNotificationsResponse response) {
    final items = response.items;
    final baseline = _lastSeen;
    final fresh = baseline == null
        ? <api.InboxItem>[]
        : items
              .where(
                (item) =>
                    !item.read &&
                    !_seen.contains(item.id) &&
                    item.createdAt.toDateTime().isAfter(baseline),
              )
              .toList()
              .reversed
              .toList();
    for (final item in items) {
      _seen.add(item.id);
      final created = item.createdAt.toDateTime();
      if (_lastSeen == null || created.isAfter(_lastSeen!)) {
        _lastSeen = created;
      }
    }
    _lastSeen ??= DateTime.fromMillisecondsSinceEpoch(0, isUtc: true);
    if (fresh.isEmpty) {
      state = state.copyWith(unreadCount: response.unreadCount);
      return;
    }
    state = state.copyWith(
      banners: [...state.banners, ...fresh],
      arrived: fresh,
      arrivals: state.arrivals + fresh.length,
      unreadCount: response.unreadCount,
    );
    _scheduleBannerDismiss();
  }

  Future<void> _register() async {
    if (_registered) return;
    try {
      final token = List.generate(
        16,
        (_) => Random.secure().nextInt(256).toRadixString(16).padLeft(2, '0'),
      ).join();
      await ref
          .read(gatewayClientProvider)
          .registerDevice(
            api.RegisterDeviceRequest(
              platform: 'android',
              pushToken: 'poll-$token',
              appVersion: '1.0.0',
            ),
          );
      _registered = true;
    } on Exception {
      return;
    }
  }

  void setUnreadCount(int count) {
    state = state.copyWith(unreadCount: count);
  }

  void dismissBanner() {
    if (state.banners.isEmpty) return;
    _bannerTimer?.cancel();
    _bannerTimer = null;
    state = state.copyWith(banners: state.banners.skip(1).toList());
    _scheduleBannerDismiss();
  }

  void _scheduleBannerDismiss() {
    if (_bannerTimer != null || state.banners.isEmpty) return;
    _bannerTimer = Timer(AppDurations.bannerVisible, dismissBanner);
  }
}
