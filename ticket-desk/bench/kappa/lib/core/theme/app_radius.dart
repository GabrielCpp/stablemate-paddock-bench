import 'package:flutter/painting.dart';

abstract final class AppRadius {
  static const double small = 8;
  static const double medium = 12;
  static const double large = 20;

  static BorderRadius get inputRadius => BorderRadius.circular(small);
  static BorderRadius get cardRadius => BorderRadius.circular(medium);
  static BorderRadius get chipRadius => BorderRadius.circular(large);
}
