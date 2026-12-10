// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'settings_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(SettingsViewModel)
const settingsViewModelProvider = SettingsViewModelProvider._();

final class SettingsViewModelProvider
    extends $AsyncNotifierProvider<SettingsViewModel, SettingsViewState> {
  const SettingsViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'settingsViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$settingsViewModelHash();

  @$internal
  @override
  SettingsViewModel create() => SettingsViewModel();
}

String _$settingsViewModelHash() => r'46888dfbdc21b0bbd6453566bc3d601509bdcf72';

abstract class _$SettingsViewModel extends $AsyncNotifier<SettingsViewState> {
  FutureOr<SettingsViewState> build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref =
        this.ref as $Ref<AsyncValue<SettingsViewState>, SettingsViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<SettingsViewState>, SettingsViewState>,
              AsyncValue<SettingsViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
