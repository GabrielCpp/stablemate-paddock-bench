import 'dart:async';

import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../auth/auth_providers.dart';
import '../../auth/session.dart';

part 'auth_store.g.dart';

@Riverpod(keepAlive: true)
class AuthStore extends _$AuthStore {
  Future<bool>? _refreshing;

  @override
  Session? build() => ref.watch(initialSessionProvider);

  Future<void> signIn() async {
    final session = await ref.read(identityProviderProvider).signIn();
    await ref.read(sessionStorageProvider).write(session);
    state = session;
  }

  Future<bool> refresh() {
    return _refreshing ??= _refresh().whenComplete(() => _refreshing = null);
  }

  Future<void> signOut() async {
    state = null;
    await ref.read(sessionStorageProvider).clear();
  }

  Future<bool> _refresh() async {
    final current = state;
    if (current == null || current.refreshToken.isEmpty) {
      await signOut();
      return false;
    }
    try {
      final fresh = await ref.read(identityProviderProvider).refresh(current);
      await ref.read(sessionStorageProvider).write(fresh);
      state = fresh;
      return true;
    } on Exception {
      await signOut();
      return false;
    }
  }
}
