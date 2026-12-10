import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import 'ticket_detail_store.dart';

part 'ticket_detail_view_model.freezed.dart';
part 'ticket_detail_view_model.g.dart';

@freezed
abstract class TicketDetailViewState with _$TicketDetailViewState {
  const factory TicketDetailViewState({
    required GetTicketDetailResponse detail,
    required TicketDetailViewActions actions,
  }) = _TicketDetailViewState;
}

class TicketDetailViewActions {
  const TicketDetailViewActions({
    required this.refresh,
    required this.sendComment,
    required this.reopen,
    required this.openAttachment,
  });

  final Future<void> Function() refresh;
  final Future<void> Function(String body) sendComment;
  final Future<void> Function() reopen;
  final Future<void> Function(String attachmentId) openAttachment;
}

@riverpod
class TicketDetailViewModel extends _$TicketDetailViewModel {
  late final TicketDetailViewActions _actions = TicketDetailViewActions(
    refresh: refresh,
    sendComment: sendComment,
    reopen: reopen,
    openAttachment: openAttachment,
  );

  @override
  Future<TicketDetailViewState> build(String ticketId) async {
    return TicketDetailViewState(detail: await _detail, actions: _actions);
  }

  Future<GetTicketDetailResponse> get _detail {
    return ref.watch(ticketDetailStoreProvider(ticketId).future);
  }

  TicketDetailStore get _store {
    return ref.read(ticketDetailStoreProvider(ticketId).notifier);
  }

  Future<void> refresh() => _store.refresh();

  Future<void> sendComment(String body) => _store.addComment(body.trim());

  Future<void> reopen() => _store.reopen();

  Future<void> openAttachment(String attachmentId) {
    return _store.openAttachment(attachmentId);
  }
}
