import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';
import '../auth/auth_store.dart';

part 'settings_view_model.freezed.dart';
part 'settings_view_model.g.dart';

enum PreferenceChannel { push, sms }

@freezed
abstract class SettingsViewState with _$SettingsViewState {
  const factory SettingsViewState({
    required Settings settings,
    required SettingsViewActions actions,
  }) = _SettingsViewState;
}

class SettingsViewActions {
  const SettingsViewActions({
    required this.setChannel,
    required this.setLocale,
    required this.setTimeZone,
    required this.signOut,
  });

  final Future<void> Function(
    String kind,
    PreferenceChannel channel,
    bool enabled,
  )
  setChannel;
  final Future<void> Function(String locale) setLocale;
  final Future<void> Function(String timeZone) setTimeZone;
  final Future<void> Function() signOut;
}

@riverpod
class SettingsViewModel extends _$SettingsViewModel {
  late final SettingsViewActions _actions = SettingsViewActions(
    setChannel: setChannel,
    setLocale: setLocale,
    setTimeZone: setTimeZone,
    signOut: signOut,
  );

  @override
  Future<SettingsViewState> build() async {
    final settings = await _client.getPreferences();
    return SettingsViewState(settings: settings, actions: _actions);
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  AuthStore get _authStore => ref.read(authStoreProvider.notifier);

  Future<void> _save(Settings settings) async {
    final saved = await _client.setPreferences(settings);
    if (ref.mounted) {
      state = AsyncData(SettingsViewState(settings: saved, actions: _actions));
    }
  }

  Future<void> setChannel(
    String kind,
    PreferenceChannel channel,
    bool enabled,
  ) async {
    final current = state.value?.settings;
    if (current == null) return;
    final next = current.deepCopy();
    final index = next.channels.indexWhere((c) => c.kind == kind);
    final preference = index < 0
        ? (ChannelPreference(kind: kind, inApp: true))
        : next.channels[index];
    switch (channel) {
      case PreferenceChannel.push:
        preference.push = enabled;
      case PreferenceChannel.sms:
        preference.sms = enabled;
    }
    if (index < 0) next.channels.add(preference);
    await _save(next);
  }

  Future<void> setLocale(String locale) async {
    final current = state.value?.settings;
    if (current == null) return;
    await _save(current.deepCopy()..locale = locale);
  }

  Future<void> setTimeZone(String timeZone) async {
    final current = state.value?.settings;
    if (current == null) return;
    await _save(current.deepCopy()..timeZone = timeZone);
  }

  Future<void> signOut() => _authStore.signOut();
}
