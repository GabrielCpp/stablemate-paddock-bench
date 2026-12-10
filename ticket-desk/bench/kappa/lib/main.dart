import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';

import 'app.dart';
import 'auth/auth_providers.dart';
import 'auth/session_storage.dart';
import 'core/config/provider_retry.dart';

Future<void> main() async {
  WidgetsFlutterBinding.ensureInitialized();
  final storage = SecureSessionStorage();
  final session = await storage.read();
  runApp(
    ProviderScope(
      retry: noAutomaticRetry,
      overrides: [
        sessionStorageProvider.overrideWithValue(storage),
        initialSessionProvider.overrideWithValue(session),
      ],
      child: const KappaApp(),
    ),
  );
}
