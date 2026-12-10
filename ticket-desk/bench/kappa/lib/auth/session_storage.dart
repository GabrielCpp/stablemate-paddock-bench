import 'dart:convert';

import 'package:flutter_secure_storage/flutter_secure_storage.dart';

import 'session.dart';

abstract interface class SessionStorage {
  Future<Session?> read();

  Future<void> write(Session session);

  Future<void> clear();
}

class SecureSessionStorage implements SessionStorage {
  SecureSessionStorage({FlutterSecureStorage? storage})
    : _storage = storage ?? const FlutterSecureStorage();

  static const String _key = 'kappa.session';

  final FlutterSecureStorage _storage;

  @override
  Future<Session?> read() async {
    final raw = await _storage.read(key: _key);
    if (raw == null) return null;
    try {
      final json = jsonDecode(raw) as Map<String, dynamic>;
      final expires = json['expiresAt'] as String?;
      return Session(
        accessToken: json['accessToken'] as String,
        refreshToken: json['refreshToken'] as String? ?? '',
        idToken: json['idToken'] as String? ?? '',
        expiresAt: expires == null ? null : DateTime.parse(expires),
      );
    } on Object {
      await clear();
      return null;
    }
  }

  @override
  Future<void> write(Session session) {
    return _storage.write(
      key: _key,
      value: jsonEncode({
        'accessToken': session.accessToken,
        'refreshToken': session.refreshToken,
        'idToken': session.idToken,
        'expiresAt': session.expiresAt?.toIso8601String(),
      }),
    );
  }

  @override
  Future<void> clear() => _storage.delete(key: _key);
}
