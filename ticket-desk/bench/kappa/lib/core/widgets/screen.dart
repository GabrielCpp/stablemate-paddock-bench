import 'package:flutter/material.dart';
import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:flutter_riverpod/misc.dart';

import '../config/context_extensions.dart';
import '../theme/design_system.dart';

abstract class Screen<VM extends Object, S> extends ConsumerWidget {
  const Screen({super.key});

  ProviderListenable<S> get viewModelProvider;

  Widget buildScreen(BuildContext context, S state);

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    return buildScreen(context, ref.watch(viewModelProvider));
  }
}

abstract class AsyncScreen<VM extends Object, S> extends ConsumerWidget {
  const AsyncScreen({super.key});

  ProviderListenable<AsyncValue<S>> get viewModelProvider;

  void onRetry(WidgetRef ref);

  Widget buildData(BuildContext context, S state);

  Widget wrap(BuildContext context, S? state, Widget body) => body;

  Widget buildLoading(BuildContext context) {
    return const Center(child: CircularProgressIndicator());
  }

  Widget buildError(BuildContext context, Object error, VoidCallback retry) {
    return Center(
      child: Padding(
        padding: const EdgeInsets.all(AppSpacing.lg),
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            Icon(Icons.error_outline, size: 48, color: context.colors.error),
            const SizedBox(height: AppSpacing.md),
            Text(
              context.l10n.loadFailed(error.toString()),
              textAlign: TextAlign.center,
            ),
            const SizedBox(height: AppSpacing.md),
            OutlinedButton(onPressed: retry, child: Text(context.l10n.retry)),
          ],
        ),
      ),
    );
  }

  @override
  Widget build(BuildContext context, WidgetRef ref) {
    final value = ref.watch(viewModelProvider);
    return value.when(
      skipLoadingOnReload: true,
      data: (state) => wrap(context, state, buildData(context, state)),
      loading: () => wrap(context, null, buildLoading(context)),
      error: (error, stack) =>
          wrap(context, null, buildError(context, error, () => onRetry(ref))),
    );
  }
}
