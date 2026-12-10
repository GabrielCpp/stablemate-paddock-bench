import 'package:flutter/material.dart';
import 'package:flutter_riverpod/misc.dart';
import 'package:go_router/go_router.dart';

import '../../../core/config/app_router.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/config/ticket_status.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../core/widgets/widgets.dart';
import '../../../l10n/generated/app_localizations.dart';
import '../../../state/tickets/new_ticket_view_model.dart';
import '../../../state/tickets/photo_picker.dart';

class NewTicketScreen extends Screen<NewTicketViewModel, NewTicketViewState> {
  const NewTicketScreen({super.key});

  @override
  ProviderListenable<NewTicketViewState> get viewModelProvider =>
      newTicketViewModelProvider;

  String? _issueText(AppLocalizations l10n, NewTicketIssue? issue) {
    return switch (issue) {
      NewTicketIssue.titleRequired => l10n.titleRequired,
      NewTicketIssue.titleTooLong => l10n.titleTooLong,
      NewTicketIssue.descriptionRequired => l10n.descriptionRequired,
      null => null,
    };
  }

  Future<void> _submit(BuildContext context, NewTicketViewState state) async {
    final router = GoRouter.of(context);
    final messenger = ScaffoldMessenger.of(context);
    final failure = context.l10n.actionFailed;
    try {
      final ticketId = await state.actions.submit();
      if (ticketId != null) {
        router.pushReplacement(AppRouter.ticketPath(ticketId));
      }
    } on Exception catch (error) {
      messenger.showSnackBar(
        SnackBar(content: Text(failure(error.toString()))),
      );
    }
  }

  Future<void> _pickPhoto(
    BuildContext context,
    NewTicketViewState state,
  ) async {
    final l10n = context.l10n;
    final source = await showModalBottomSheet<PhotoSource>(
      context: context,
      builder: (sheet) => SafeArea(
        child: Column(
          mainAxisSize: MainAxisSize.min,
          children: [
            ListTile(
              leading: const Icon(Icons.photo_camera_outlined),
              title: Text(l10n.takePhoto),
              onTap: () => Navigator.pop(sheet, PhotoSource.camera),
            ),
            ListTile(
              leading: const Icon(Icons.photo_library_outlined),
              title: Text(l10n.chooseFromGallery),
              onTap: () => Navigator.pop(sheet, PhotoSource.gallery),
            ),
          ],
        ),
      ),
    );
    if (source != null) await state.actions.attach(source);
  }

  @override
  Widget buildScreen(BuildContext context, NewTicketViewState state) {
    final l10n = context.l10n;
    final actions = state.actions;
    final showIssues = state.hasChanges;
    return Scaffold(
      appBar: AppBar(title: Text(l10n.newTicket)),
      body: ListView(
        padding: const EdgeInsets.all(AppSpacing.md),
        children: [
          TextFormField(
            enabled: !state.isSubmitting,
            textCapitalization: TextCapitalization.sentences,
            textInputAction: TextInputAction.next,
            onChanged: actions.updateTitle,
            decoration: InputDecoration(
              labelText: l10n.titleLabel,
              errorText: showIssues
                  ? _issueText(l10n, state.issues[NewTicketField.title])
                  : null,
            ),
          ),
          if (state.suggestions.isNotEmpty) ...[
            const SizedBox(height: AppSpacing.sm),
            Card(
              child: Padding(
                padding: const EdgeInsets.symmetric(vertical: AppSpacing.sm),
                child: Column(
                  crossAxisAlignment: CrossAxisAlignment.start,
                  children: [
                    Padding(
                      padding: const EdgeInsets.symmetric(
                        horizontal: AppSpacing.md,
                      ),
                      child: Semantics(
                        header: true,
                        child: Text(
                          l10n.suggestedArticles,
                          style: context.textTheme.titleSmall,
                        ),
                      ),
                    ),
                    for (final article in state.suggestions)
                      ArticleTile(
                        key: ValueKey(article.id),
                        article: article,
                        onTap: () =>
                            context.push(AppRouter.articlePath(article.id)),
                      ),
                  ],
                ),
              ),
            ),
          ],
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
              errorText: showIssues
                  ? _issueText(l10n, state.issues[NewTicketField.description])
                  : null,
            ),
          ),
          const SizedBox(height: AppSpacing.md),
          Semantics(
            header: true,
            child: Text(
              l10n.categoryLabel,
              style: context.textTheme.titleSmall,
            ),
          ),
          const SizedBox(height: AppSpacing.sm),
          Wrap(
            spacing: AppSpacing.sm,
            children: [
              for (final category in selectableCategories)
                ChoiceChip(
                  label: Text(categoryLabel(l10n, category)),
                  selected: state.category == category,
                  onSelected: state.isSubmitting
                      ? null
                      : (_) => actions.updateCategory(category),
                ),
            ],
          ),
          const SizedBox(height: AppSpacing.md),
          Semantics(
            header: true,
            child: Text(
              l10n.priorityLabel,
              style: context.textTheme.titleSmall,
            ),
          ),
          const SizedBox(height: AppSpacing.sm),
          SegmentedButton<String>(
            segments: [
              ButtonSegment(value: 'low', label: Text(l10n.priorityLow)),
              ButtonSegment(value: 'normal', label: Text(l10n.priorityNormal)),
            ],
            selected: {state.priority},
            onSelectionChanged: state.isSubmitting
                ? null
                : (selection) => actions.updatePriority(selection.first),
          ),
          if (state.devices.isNotEmpty) ...[
            const SizedBox(height: AppSpacing.md),
            Semantics(
              header: true,
              child: Text(
                l10n.deviceLabel,
                style: context.textTheme.titleSmall,
              ),
            ),
            const SizedBox(height: AppSpacing.sm),
            Wrap(
              spacing: AppSpacing.sm,
              children: [
                for (final device in state.devices)
                  ChoiceChip(
                    label: Text('${device.model} (${device.tag})'),
                    selected: state.assetId == device.id,
                    onSelected: state.isSubmitting
                        ? null
                        : (_) => actions.selectDevice(device.id),
                  ),
              ],
            ),
          ],
          const SizedBox(height: AppSpacing.md),
          Semantics(
            header: true,
            child: Text(
              l10n.attachmentsLabel,
              style: context.textTheme.titleSmall,
            ),
          ),
          for (final draft in state.attachments)
            ListTile(
              key: ValueKey(draft.key),
              dense: true,
              contentPadding: EdgeInsets.zero,
              leading: const Icon(Icons.image_outlined),
              title: Text(draft.name),
              subtitle: Text(switch (draft.status) {
                UploadStatus.uploading => l10n.attachmentUploading,
                UploadStatus.ready => l10n.attachmentReady,
                UploadStatus.failed => l10n.attachmentFailed,
              }),
              trailing: IconButton(
                tooltip: l10n.removeAttachment,
                icon: const Icon(Icons.close),
                onPressed: () => actions.removeAttachment(draft.key),
              ),
            ),
          const SizedBox(height: AppSpacing.sm),
          OutlinedButton.icon(
            onPressed: state.isSubmitting
                ? null
                : () => _pickPhoto(context, state),
            icon: const Icon(Icons.add_a_photo_outlined),
            label: Text(l10n.addPhoto),
          ),
          const SizedBox(height: AppSpacing.lg),
          FilledButton(
            onPressed: state.canSubmit ? () => _submit(context, state) : null,
            child: state.isSubmitting
                ? const SizedBox(
                    width: 20,
                    height: 20,
                    child: CircularProgressIndicator(strokeWidth: 2),
                  )
                : Text(l10n.submitTicket),
          ),
        ],
      ),
    );
  }
}
