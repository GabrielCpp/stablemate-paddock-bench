import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';

part 'devices_view_model.freezed.dart';
part 'devices_view_model.g.dart';

@freezed
abstract class DevicesViewState with _$DevicesViewState {
  const factory DevicesViewState({
    @Default([]) List<AssetCard> devices,
    required DevicesViewActions actions,
  }) = _DevicesViewState;
}

class DevicesViewActions {
  const DevicesViewActions({required this.refresh});

  final Future<void> Function() refresh;
}

@riverpod
class DevicesViewModel extends _$DevicesViewModel {
  late final DevicesViewActions _actions = DevicesViewActions(refresh: refresh);

  @override
  Future<DevicesViewState> build() async {
    final response = await _client.listMyAssets();
    return DevicesViewState(devices: response.assets, actions: _actions);
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  Future<void> refresh() async {
    final response = await _client.listMyAssets();
    if (ref.mounted) {
      state = AsyncData(
        DevicesViewState(devices: response.assets, actions: _actions),
      );
    }
  }
}
