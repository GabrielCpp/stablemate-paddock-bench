// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'inbox_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(InboxViewModel)
const inboxViewModelProvider = InboxViewModelProvider._();

final class InboxViewModelProvider
    extends $AsyncNotifierProvider<InboxViewModel, InboxViewState> {
  const InboxViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'inboxViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$inboxViewModelHash();

  @$internal
  @override
  InboxViewModel create() => InboxViewModel();
}

String _$inboxViewModelHash() => r'94c1193170a89b0b607e17c1d7ab3ace0a0cfe6c';

abstract class _$InboxViewModel extends $AsyncNotifier<InboxViewState> {
  FutureOr<InboxViewState> build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<AsyncValue<InboxViewState>, InboxViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<InboxViewState>, InboxViewState>,
              AsyncValue<InboxViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
