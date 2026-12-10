// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'sign_in_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(SignInViewModel)
const signInViewModelProvider = SignInViewModelProvider._();

final class SignInViewModelProvider
    extends $NotifierProvider<SignInViewModel, SignInViewState> {
  const SignInViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'signInViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$signInViewModelHash();

  @$internal
  @override
  SignInViewModel create() => SignInViewModel();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(SignInViewState value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<SignInViewState>(value),
    );
  }
}

String _$signInViewModelHash() => r'23ea1c4af3437cfe430fae25d7a7231321e9e533';

abstract class _$SignInViewModel extends $Notifier<SignInViewState> {
  SignInViewState build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<SignInViewState, SignInViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<SignInViewState, SignInViewState>,
              SignInViewState,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
