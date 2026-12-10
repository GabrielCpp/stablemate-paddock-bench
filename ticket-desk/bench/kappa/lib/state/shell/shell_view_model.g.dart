// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'shell_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(ShellViewModel)
const shellViewModelProvider = ShellViewModelProvider._();

final class ShellViewModelProvider
    extends $NotifierProvider<ShellViewModel, ShellViewState> {
  const ShellViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'shellViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$shellViewModelHash();

  @$internal
  @override
  ShellViewModel create() => ShellViewModel();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(ShellViewState value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<ShellViewState>(value),
    );
  }
}

String _$shellViewModelHash() => r'20d5d967366b4fcfc1b9de2dfa803b5279b8a0cd';

abstract class _$ShellViewModel extends $Notifier<ShellViewState> {
  ShellViewState build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<ShellViewState, ShellViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<ShellViewState, ShellViewState>,
              ShellViewState,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
