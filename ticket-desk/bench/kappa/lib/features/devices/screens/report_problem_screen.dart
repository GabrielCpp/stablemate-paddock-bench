import 'package:flutter/material.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../state/devices/report_problem_view_model.dart';

class ReportProblemScreen
    extends Screen<ReportProblemViewModel, ReportProblemViewState> {
  const ReportProblemScreen({super.key, required this.assetId});

  final String assetId;

  @override
  ProviderListenable<ReportProblemViewState> get viewModelProvider =>
      reportProblemViewModelProvider(assetId);

  Future<void> _submit(
    BuildContext context,
    ReportProblemViewState state,
  ) async {
    final router = GoRouter.of(context);
    final messenger = ScaffoldMessenger.of(context);
    final l10n = context.l10n;
    try {
      final ticketId = await state.actions.submit();
      if (ticketId != null) {
        messenger.showSnackBar(SnackBar(content: Text(l10n.reportSent)));
        router.pushReplacement(AppRouter.ticketPath(ticketId));
      }
    } on Exception catch (error) {
      messenger.showSnackBar(
        SnackBar(content: Text(l10n.actionFailed(error.toString()))),
      );
    }
  }

  @override
  Widget buildScreen(BuildContext context, ReportProblemViewState state) {
    final l10n = context.l10n;
    final actions = state.actions;
    return Scaffold(
      appBar: AppBar(title: Text(l10n.reportProblem)),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.md),
        children: [
          TextFormField(
            enabled: !state.isSubmitting,
            textCapitalization: TextCapitalization.sentences,
            textInputAction: TextInputAction.next,
            onChanged: actions.updateTitle,
            decoration: InputDecoration(
              labelText: l10n.reportTitleLabel,
              errorText: state.hasChanges && state.titleMissing
                  ? l10n.titleRequired
                  : null,
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          TextFormField(
            enabled: !state.isSubmitting,
            minLines: 4,
            maxLines: 8,
            textCapitalization: TextCapitalization.sentences,
            keyboardType: TextInputType.multiline,
            onChanged: actions.updateDescription,
            decoration: InputDecoration(
              labelText: l10n.descriptionLabel,
              alignLabelWithHint: true,
              errorText: state.hasChanges && state.descriptionMissing
                  ? l10n.descriptionRequired
                  : null,
            ),
          ),
          const SizedBox(height: AppSpacing.lg),
          FilledButton(
            onPressed: state.isSubmitting
                ? null
                : () => _submit(context, state),
            child: Text(l10n.reportSend),
          ),
        ],
      ),
    );
  }
}
