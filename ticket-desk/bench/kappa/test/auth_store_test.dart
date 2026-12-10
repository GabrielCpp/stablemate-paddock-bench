import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:kappa/auth/auth_providers.dart';
import 'package:kappa/auth/identity_provider.dart';
import 'package:kappa/auth/session.dart';
import 'package:kappa/auth/session_storage.dart';
import 'package:kappa/state/auth/auth_store.dart';

class _FakeIdentity implements IdentityProvider {
  _FakeIdentity({this.failRefresh = false});

  final bool failRefresh;
  int refreshes = 0;

  @override
  Future<Session> signIn() async =>
      const Session(accessToken: 'access-1', refreshToken: 'refresh-1');

  @override
  Future<Session> refresh(Session session) async {
    refreshes++;
    await Future<void>.delayed(const Duration(milliseconds: 10));
    if (failRefresh) throw Exception('revoked');
    return Session(
      accessToken: 'access-${refreshes + 1}',
      refreshToken: session.refreshToken,
    );
  }
}

class _MemoryStorage implements SessionStorage {
  Session? stored;

  @override
  Future<Session?> read() async => stored;

  @override
  Future<void> write(Session session) async => stored = session;

  @override
  Future<void> clear() async => stored = null;
}

void main() {
  const signedIn = Session(accessToken: 'access-1', refreshToken: 'refresh-1');

  ProviderContainer containerFor(
    _FakeIdentity identity,
    _MemoryStorage storage, {
    Session? session = signedIn,
  }) {
    final container = ProviderContainer(
      overrides: [
        identityProviderProvider.overrideWithValue(identity),
        sessionStorageProvider.overrideWithValue(storage),
        initialSessionProvider.overrideWithValue(session),
      ],
    );
    addTearDown(container.dispose);
    return container;
  }

  test('refresh swaps in the new tokens and persists them', () async {
    final storage = _MemoryStorage();
    final container = containerFor(_FakeIdentity(), storage);

    final refreshed = await container
        .read(authStoreProvider.notifier)
        .refresh();

    expect(refreshed, isTrue);
    expect(container.read(authStoreProvider)?.accessToken, 'access-2');
    expect(storage.stored?.accessToken, 'access-2');
  });

  test('concurrent refreshes share one token request', () async {
    final identity = _FakeIdentity();
    final container = containerFor(identity, _MemoryStorage());
    final store = container.read(authStoreProvider.notifier);

    final results = await Future.wait([store.refresh(), store.refresh()]);

    expect(results, [true, true]);
    expect(identity.refreshes, 1);
  });

  test('a rejected refresh signs the user out', () async {
    final storage = _MemoryStorage()..stored = signedIn;
    final container = containerFor(_FakeIdentity(failRefresh: true), storage);

    final refreshed = await container
        .read(authStoreProvider.notifier)
        .refresh();

    expect(refreshed, isFalse);
    expect(container.read(authStoreProvider), isNull);
    expect(storage.stored, isNull);
  });

  test('refresh without a refresh token signs out', () async {
    final container = containerFor(
      _FakeIdentity(),
      _MemoryStorage(),
      session: const Session(accessToken: 'access-1'),
    );

    final refreshed = await container
        .read(authStoreProvider.notifier)
        .refresh();

    expect(refreshed, isFalse);
    expect(container.read(authStoreProvider), isNull);
  });

  test('sign in stores the session', () async {
    final storage = _MemoryStorage();
    final container = containerFor(_FakeIdentity(), storage, session: null);

    await container.read(authStoreProvider.notifier).signIn();

    expect(container.read(authStoreProvider)?.accessToken, 'access-1');
    expect(storage.stored?.refreshToken, 'refresh-1');
  });
}
