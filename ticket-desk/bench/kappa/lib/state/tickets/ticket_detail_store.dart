import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';
import 'package:url_launcher/url_launcher.dart';

import '../../api/zeta_api.dart';
import '../../auth/auth_providers.dart';
import '../../core/http/http_providers.dart';
import '../../core/http/storage_url.dart';
import '../notifications/notifications_store.dart';
import 'tickets_store.dart';

part 'ticket_detail_store.g.dart';

@riverpod
class TicketDetailStore extends _$TicketDetailStore {
  @override
  Future<GetTicketDetailResponse> build(String ticketId) async {
    ref.listen(
      notificationsStoreProvider.select((state) => state.arrivals),
      (previous, next) => _refreshIfMentioned(),
    );
    return _fetch();
  }

  Future<GetTicketDetailResponse> _fetch() {
    return ref.read(gatewayClientProvider).getTicketDetail(ticketId);
  }

  Future<void> _refreshIfMentioned() async {
    final arrived = ref.read(notificationsStoreProvider).arrived;
    if (arrived.any((item) => item.ticketId == ticketId)) {
      await refresh();
    }
  }

  Future<void> refresh() async {
    final previous = state;
    try {
      final fresh = await _fetch();
      if (ref.mounted) state = AsyncData(fresh);
    } on Exception catch (error, stack) {
      if (!ref.mounted) return;
      state = previous.hasValue ? previous : AsyncError(error, stack);
    }
  }

  Future<void> addComment(String body) async {
    await ref
        .read(gatewayClientProvider)
        .addComment(AddCommentRequest(ticketId: ticketId, body: body));
    await refresh();
    ref.invalidate(ticketsStoreProvider);
  }

  Future<void> reopen() async {
    await ref.read(gatewayClientProvider).reopenTicket(ticketId);
    await refresh();
    ref.invalidate(ticketsStoreProvider);
  }

  Future<void> openAttachment(String attachmentId) async {
    final response = await ref
        .read(gatewayClientProvider)
        .getAttachmentUrl(attachmentId);
    await launchUrl(
      reachableStorageUrl(Uri.parse(response.url), ref.read(appConfigProvider)),
      mode: LaunchMode.externalApplication,
    );
  }
}
