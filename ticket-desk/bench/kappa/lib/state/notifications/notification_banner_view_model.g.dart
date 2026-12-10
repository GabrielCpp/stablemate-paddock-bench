// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'notification_banner_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(NotificationBannerViewModel)
const notificationBannerViewModelProvider =
    NotificationBannerViewModelProvider._();

final class NotificationBannerViewModelProvider
    extends
        $NotifierProvider<
          NotificationBannerViewModel,
          NotificationBannerViewState
        > {
  const NotificationBannerViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'notificationBannerViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$notificationBannerViewModelHash();

  @$internal
  @override
  NotificationBannerViewModel create() => NotificationBannerViewModel();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(NotificationBannerViewState value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<NotificationBannerViewState>(value),
    );
  }
}

String _$notificationBannerViewModelHash() =>
    r'41f31f2f06befed41e35029f215824c335b54f51';

abstract class _$NotificationBannerViewModel
    extends $Notifier<NotificationBannerViewState> {
  NotificationBannerViewState build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref =
        this.ref
            as $Ref<NotificationBannerViewState, NotificationBannerViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<
                NotificationBannerViewState,
                NotificationBannerViewState
              >,
              NotificationBannerViewState,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
