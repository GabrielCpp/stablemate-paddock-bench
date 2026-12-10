// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'help_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(HelpViewModel)
const helpViewModelProvider = HelpViewModelProvider._();

final class HelpViewModelProvider
    extends $AsyncNotifierProvider<HelpViewModel, HelpViewState> {
  const HelpViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'helpViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$helpViewModelHash();

  @$internal
  @override
  HelpViewModel create() => HelpViewModel();
}

String _$helpViewModelHash() => r'cc560268b460dafdb433927d231b350e0f67a2cf';

abstract class _$HelpViewModel extends $AsyncNotifier<HelpViewState> {
  FutureOr<HelpViewState> build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<AsyncValue<HelpViewState>, HelpViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<HelpViewState>, HelpViewState>,
              AsyncValue<HelpViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
