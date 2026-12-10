import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import 'auth_store.dart';

part 'sign_in_view_model.freezed.dart';
part 'sign_in_view_model.g.dart';

@freezed
abstract class SignInViewState with _$SignInViewState {
  const factory SignInViewState({
    @Default(false) bool isSubmitting,
    @Default('') String submitError,
    required SignInViewActions actions,
  }) = _SignInViewState;
}

class SignInViewActions {
  const SignInViewActions({required this.signIn});

  final Future<void> Function() signIn;
}

@riverpod
class SignInViewModel extends _$SignInViewModel {
  late final SignInViewActions _actions = SignInViewActions(signIn: signIn);

  @override
  SignInViewState build() => SignInViewState(actions: _actions);

  AuthStore get _authStore => ref.read(authStoreProvider.notifier);

  Future<void> signIn() async {
    if (state.isSubmitting) return;
    state = state.copyWith(isSubmitting: true, submitError: '');
    try {
      await _authStore.signIn();
    } on Exception catch (error) {
      if (ref.mounted) state = state.copyWith(submitError: error.toString());
    } finally {
      if (ref.mounted) state = state.copyWith(isSubmitting: false);
    }
  }
}
