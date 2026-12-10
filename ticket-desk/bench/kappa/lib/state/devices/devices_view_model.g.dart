// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'devices_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(DevicesViewModel)
const devicesViewModelProvider = DevicesViewModelProvider._();

final class DevicesViewModelProvider
    extends $AsyncNotifierProvider<DevicesViewModel, DevicesViewState> {
  const DevicesViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'devicesViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$devicesViewModelHash();

  @$internal
  @override
  DevicesViewModel create() => DevicesViewModel();
}

String _$devicesViewModelHash() => r'38b26b5a524a9dc42f6958b677a4438aebac23af';

abstract class _$DevicesViewModel extends $AsyncNotifier<DevicesViewState> {
  FutureOr<DevicesViewState> build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref =
        this.ref as $Ref<AsyncValue<DevicesViewState>, DevicesViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<DevicesViewState>, DevicesViewState>,
              AsyncValue<DevicesViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
