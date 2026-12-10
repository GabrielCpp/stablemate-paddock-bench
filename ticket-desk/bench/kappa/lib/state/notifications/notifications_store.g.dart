// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notifications_store.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(NotificationsStore)
const notificationsStoreProvider = NotificationsStoreProvider._();

final class NotificationsStoreProvider
    extends $NotifierProvider<NotificationsStore, NotificationsState> {
  const NotificationsStoreProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'notificationsStoreProvider',
        isAutoDispose: false,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$notificationsStoreHash();

  @$internal
  @override
  NotificationsStore create() => NotificationsStore();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(NotificationsState value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<NotificationsState>(value),
    );
  }
}

String _$notificationsStoreHash() =>
    r'cd0c0304dd5ef0a130a9be0e2e68c691f7702880';

abstract class _$NotificationsStore extends $Notifier<NotificationsState> {
  NotificationsState build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<NotificationsState, NotificationsState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<NotificationsState, NotificationsState>,
              NotificationsState,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
