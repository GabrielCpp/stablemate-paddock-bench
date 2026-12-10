import 'package:flutter/widgets.dart';
import 'package:intl/intl.dart';
import 'package:protobuf/well_known_types/google/protobuf/timestamp.pb.dart';

String formatTimestamp(BuildContext context, Timestamp timestamp) {
  final locale = Localizations.localeOf(context).toString();
  return DateFormat.yMMMd(
    locale,
  ).add_jm().format(timestamp.toDateTime().toLocal());
}

String formatBytes(int bytes) {
  if (bytes < 1024) return '$bytes B';
  if (bytes < 1024 * 1024) return '${(bytes / 1024).toStringAsFixed(1)} KB';
  return '${(bytes / (1024 * 1024)).toStringAsFixed(1)} MB';
}
