import 'dart:async';

import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';
import 'attachment_uploader.dart';
import 'photo_picker.dart';
import 'tickets_store.dart';

part 'new_ticket_view_model.freezed.dart';
part 'new_ticket_view_model.g.dart';

enum NewTicketField { title, description }

enum NewTicketIssue { titleRequired, titleTooLong, descriptionRequired }

enum UploadStatus { uploading, ready, failed }

const int maxTitleLength = 120;

const Duration suggestionDelay = Duration(milliseconds: 400);

@freezed
abstract class AttachmentDraft with _$AttachmentDraft {
  const factory AttachmentDraft({
    required String key,
    required String name,
    @Default('') String id,
    @Default(UploadStatus.uploading) UploadStatus status,
  }) = _AttachmentDraft;
}

@freezed
abstract class NewTicketViewState with _$NewTicketViewState {
  const NewTicketViewState._();

  const factory NewTicketViewState({
    @Default('') String title,
    @Default('') String description,
    @Default('software') String category,
    @Default('normal') String priority,
    @Default('') String assetId,
    @Default([]) List<AssetCard> devices,
    @Default([]) List<ArticleSummary> suggestions,
    @Default([]) List<AttachmentDraft> attachments,
    @Default({}) Map<NewTicketField, NewTicketIssue> issues,
    @Default(false) bool hasChanges,
    @Default(false) bool isSubmitting,
    required NewTicketViewActions actions,
  }) = _NewTicketViewState;

  bool get isUploading =>
      attachments.any((draft) => draft.status == UploadStatus.uploading);

  bool get canSubmit => !isSubmitting && !isUploading;
}

class NewTicketViewActions {
  const NewTicketViewActions({
    required this.updateTitle,
    required this.updateDescription,
    required this.updateCategory,
    required this.updatePriority,
    required this.selectDevice,
    required this.attach,
    required this.removeAttachment,
    required this.submit,
  });

  final void Function(String value) updateTitle;
  final void Function(String value) updateDescription;
  final void Function(String value) updateCategory;
  final void Function(String value) updatePriority;
  final void Function(String assetId) selectDevice;
  final Future<void> Function(PhotoSource source) attach;
  final void Function(String key) removeAttachment;
  final Future<String?> Function() submit;
}

@riverpod
class NewTicketViewModel extends _$NewTicketViewModel {
  Timer? _suggestTimer;
  int _attachmentSeq = 0;

  late final NewTicketViewActions _actions = NewTicketViewActions(
    updateTitle: updateTitle,
    updateDescription: updateDescription,
    updateCategory: updateCategory,
    updatePriority: updatePriority,
    selectDevice: selectDevice,
    attach: attach,
    removeAttachment: removeAttachment,
    submit: submit,
  );

  @override
  NewTicketViewState build() {
    ref.onDispose(() => _suggestTimer?.cancel());
    Future.microtask(_loadDevices);
    return NewTicketViewState(actions: _actions);
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  AttachmentUploader get _uploader => ref.read(attachmentUploaderProvider);

  PhotoPicker get _picker => ref.read(photoPickerProvider);

  Future<void> _loadDevices() async {
    try {
      final response = await _client.listMyAssets();
      if (ref.mounted) state = state.copyWith(devices: response.assets);
    } on Exception {
      return;
    }
  }

  void updateTitle(String value) {
    state = state.copyWith(title: value, hasChanges: true);
    _validate();
    _suggestTimer?.cancel();
    if (value.trim().length < 3) {
      state = state.copyWith(suggestions: const []);
      return;
    }
    _suggestTimer = Timer(suggestionDelay, _suggest);
  }

  Future<void> _suggest() async {
    final title = state.title.trim();
    try {
      final response = await _client.suggestArticles(
        title: title,
        category: state.category,
      );
      if (ref.mounted && state.title.trim() == title) {
        state = state.copyWith(suggestions: response.articles);
      }
    } on Exception {
      return;
    }
  }

  void updateDescription(String value) {
    state = state.copyWith(description: value, hasChanges: true);
    _validate();
  }

  void updateCategory(String value) {
    state = state.copyWith(category: value, hasChanges: true);
  }

  void updatePriority(String value) {
    state = state.copyWith(priority: value, hasChanges: true);
  }

  void selectDevice(String assetId) {
    state = state.copyWith(
      assetId: state.assetId == assetId ? '' : assetId,
      hasChanges: true,
    );
  }

  Future<void> attach(PhotoSource source) async {
    final photo = await _picker.pick(source);
    if (photo == null || !ref.mounted) return;
    final key = 'draft-${_attachmentSeq++}';
    state = state.copyWith(
      attachments: [
        ...state.attachments,
        AttachmentDraft(key: key, name: photo.name),
      ],
    );
    try {
      final info = await _uploader.upload(photo);
      _setDraft(
        key,
        (draft) => draft.copyWith(id: info.id, status: UploadStatus.ready),
      );
    } on Exception {
      _setDraft(key, (draft) => draft.copyWith(status: UploadStatus.failed));
    }
  }

  void _setDraft(String key, AttachmentDraft Function(AttachmentDraft) change) {
    if (!ref.mounted) return;
    state = state.copyWith(
      attachments: [
        for (final draft in state.attachments)
          draft.key == key ? change(draft) : draft,
      ],
    );
  }

  void removeAttachment(String key) {
    state = state.copyWith(
      attachments: state.attachments.where((d) => d.key != key).toList(),
    );
  }

  Map<NewTicketField, NewTicketIssue> _issues() {
    final issues = <NewTicketField, NewTicketIssue>{};
    final title = state.title.trim();
    if (title.isEmpty) {
      issues[NewTicketField.title] = NewTicketIssue.titleRequired;
    } else if (title.length > maxTitleLength) {
      issues[NewTicketField.title] = NewTicketIssue.titleTooLong;
    }
    if (state.description.trim().isEmpty) {
      issues[NewTicketField.description] = NewTicketIssue.descriptionRequired;
    }
    return issues;
  }

  void _validate() {
    state = state.copyWith(issues: _issues());
  }

  Future<String?> submit() async {
    final issues = _issues();
    state = state.copyWith(issues: issues, hasChanges: true);
    if (issues.isNotEmpty || !state.canSubmit) return null;
    state = state.copyWith(isSubmitting: true);
    try {
      final response = await _client.createTicket(
        CreateTicketRequest(
          title: state.title.trim(),
          description: state.description.trim(),
          category: state.category,
          priority: state.priority,
          assetIds: [if (state.assetId.isNotEmpty) state.assetId],
          attachmentIds: [
            for (final draft in state.attachments)
              if (draft.status == UploadStatus.ready) draft.id,
          ],
        ),
      );
      ref.invalidate(ticketsStoreProvider);
      return response.ticket.id;
    } finally {
      if (ref.mounted) state = state.copyWith(isSubmitting: false);
    }
  }
}
