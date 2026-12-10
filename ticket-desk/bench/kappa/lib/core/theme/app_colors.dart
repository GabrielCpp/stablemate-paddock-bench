import 'package:flutter/material.dart';

abstract final class AppColors {
  static const Color seed = Color(0xFF1F6FEB);

  static final ColorScheme lightColorScheme = ColorScheme.fromSeed(
    seedColor: seed,
  );

  static final ColorScheme darkColorScheme = ColorScheme.fromSeed(
    seedColor: seed,
    brightness: Brightness.dark,
  );
}
