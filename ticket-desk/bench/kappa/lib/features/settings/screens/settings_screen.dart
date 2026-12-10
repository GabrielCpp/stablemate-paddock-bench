import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';

import '../../../api/zeta_api.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../state/settings/settings_view_model.dart';
import '../../notifications/notification_kind.dart';

class SettingsScreen extends AsyncScreen<SettingsViewModel, SettingsViewState> {
  const SettingsScreen({super.key});

  @override
  ProviderListenable<AsyncValue<SettingsViewState>> get viewModelProvider =>
      settingsViewModelProvider;

  @override
  void onRetry(WidgetRef ref) {
    ref.invalidate(settingsViewModelProvider);
  }

  @override
  Widget wrap(BuildContext context, SettingsViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(title: Text(context.l10n.settingsTitle)),
      body: body,
    );
  }

  ChannelPreference _preferenceFor(Settings settings, String kind) {
    return settings.channels.firstWhere(
      (c) => c.kind == kind,
      orElse: () => ChannelPreference(kind: kind, inApp: true),
    );
  }

  Future<void> _guard(
    BuildContext context,
    Future<void> Function() action,
  ) async {
    final messenger = ScaffoldMessenger.of(context);
    final l10n = context.l10n;
    try {
      await action();
    } on Exception catch (error) {
      messenger.showSnackBar(
        SnackBar(content: Text(l10n.actionFailed(error.toString()))),
      );
    }
  }

  @override
  Widget buildData(BuildContext context, SettingsViewState state) {
    final l10n = context.l10n;
    final actions = state.actions;
    return ListView(
      padding: const EdgeInsets.all(AppSpacing.md),
      children: [
        Semantics(
          header: true,
          child: Text(
            l10n.notificationsHeading,
            style: context.textTheme.titleMedium,
          ),
        ),
        const SizedBox(height: AppSpacing.xs),
        Text(l10n.inAppAlwaysOn, style: context.textTheme.bodySmall),
        const SizedBox(height: AppSpacing.sm),
        for (final kind in notificationKinds)
          _KindRow(
            key: ValueKey(kind),
            label: kindLabel(l10n, kind),
            preference: _preferenceFor(state.settings, kind),
            onPush: (value) => _guard(
              context,
              () => actions.setChannel(kind, PreferenceChannel.push, value),
            ),
            onSms: (value) => _guard(
              context,
              () => actions.setChannel(kind, PreferenceChannel.sms, value),
            ),
          ),
        const SizedBox(height: AppSpacing.lg),
        TextFormField(
          initialValue: state.settings.locale,
          decoration: InputDecoration(labelText: l10n.localeLabel),
          onFieldSubmitted: (value) =>
              _guard(context, () => actions.setLocale(value.trim())),
        ),
        const SizedBox(height: AppSpacing.md),
        TextFormField(
          initialValue: state.settings.timeZone,
          decoration: InputDecoration(labelText: l10n.timeZoneLabel),
          onFieldSubmitted: (value) =>
              _guard(context, () => actions.setTimeZone(value.trim())),
        ),
        const SizedBox(height: AppSpacing.xl),
        OutlinedButton.icon(
          onPressed: actions.signOut,
          icon: const Icon(Icons.logout),
          label: Text(l10n.signOut),
        ),
      ],
    );
  }
}

class _KindRow extends StatelessWidget {
  const _KindRow({
    super.key,
    required this.label,
    required this.preference,
    required this.onPush,
    required this.onSms,
  });

  final String label;
  final ChannelPreference preference;
  final ValueChanged<bool> onPush;
  final ValueChanged<bool> onSms;

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    return Column(
      crossAxisAlignment: CrossAxisAlignment.start,
      children: [
        Text(label, style: context.textTheme.titleSmall),
        Row(
          children: [
            Expanded(
              child: CheckboxListTile(
                dense: true,
                contentPadding: EdgeInsets.zero,
                controlAffinity: ListTileControlAffinity.leading,
                title: Text(l10n.channelPush),
                value: preference.push,
                onChanged: (value) => onPush(value ?? false),
              ),
            ),
            Expanded(
              child: CheckboxListTile(
                dense: true,
                contentPadding: EdgeInsets.zero,
                controlAffinity: ListTileControlAffinity.leading,
                title: Text(l10n.channelSms),
                value: preference.sms,
                onChanged: (value) => onSms(value ?? false),
              ),
            ),
            Expanded(
              child: CheckboxListTile(
                dense: true,
                contentPadding: EdgeInsets.zero,
                controlAffinity: ListTileControlAffinity.leading,
                title: Text(l10n.channelInApp),
                value: true,
                onChanged: null,
              ),
            ),
          ],
        ),
      ],
    );
  }
}
