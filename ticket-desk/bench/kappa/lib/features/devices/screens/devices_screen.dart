import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/config/format.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../state/devices/devices_view_model.dart';

class DevicesScreen extends AsyncScreen<DevicesViewModel, DevicesViewState> {
  const DevicesScreen({super.key});

  @override
  ProviderListenable<AsyncValue<DevicesViewState>> get viewModelProvider =>
      devicesViewModelProvider;

  @override
  void onRetry(WidgetRef ref) {
    ref.read(devicesViewModelProvider.notifier).refresh();
  }

  @override
  Widget wrap(BuildContext context, DevicesViewState? state, Widget body) {
    return Scaffold(
      appBar: AppBar(title: Text(context.l10n.devicesTitle)),
      body: body,
    );
  }

  @override
  Widget buildData(BuildContext context, DevicesViewState state) {
    final l10n = context.l10n;
    if (state.devices.isEmpty) {
      return Center(child: Text(l10n.noDevices));
    }
    return RefreshIndicator(
      onRefresh: state.actions.refresh,
      child: ListView.separated(
        padding: const EdgeInsets.all(AppSpacing.md),
        itemCount: state.devices.length,
        separatorBuilder: (_, _) => const SizedBox(height: AppSpacing.sm),
        itemBuilder: (context, index) {
          final device = state.devices[index];
          return Card(
            key: ValueKey(device.id),
            child: Padding(
              padding: const EdgeInsets.all(AppSpacing.md),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.start,
                children: [
                  Text(device.model, style: context.textTheme.titleMedium),
                  const SizedBox(height: AppSpacing.xs),
                  Text(
                    '${device.tag} · ${device.kind} · ${device.location}',
                    style: context.textTheme.bodySmall?.copyWith(
                      color: context.colors.onSurfaceVariant,
                    ),
                  ),
                  if (device.hasWarrantyEnd())
                    Text(
                      l10n.deviceWarranty(
                        formatTimestamp(context, device.warrantyEnd),
                      ),
                      style: context.textTheme.bodySmall,
                    ),
                  const SizedBox(height: AppSpacing.sm),
                  OutlinedButton.icon(
                    onPressed: () =>
                        context.push(AppRouter.reportPath(device.id)),
                    icon: const Icon(Icons.report_problem_outlined),
                    label: Text(l10n.reportProblem),
                  ),
                ],
              ),
            ),
          );
        },
      ),
    );
  }
}
