import 'package:flutter_riverpod/flutter_riverpod.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/http_providers.dart';
import '../notifications/notifications_store.dart';

part 'tickets_store.g.dart';

enum TicketSortOrder { newestFirst, oldestFirst }

@Riverpod(keepAlive: true)
class TicketSortStore extends _$TicketSortStore {
  @override
  TicketSortOrder build() => TicketSortOrder.newestFirst;

  void toggle() {
    state = state == TicketSortOrder.newestFirst
        ? TicketSortOrder.oldestFirst
        : TicketSortOrder.newestFirst;
  }
}

@riverpod
class TicketsStore extends _$TicketsStore {
  static const int _maxPages = 10;

  @override
  Future<List<TicketSummary>> build() async {
    ref.listen(
      notificationsStoreProvider.select((state) => state.arrivals),
      (previous, next) => refresh(),
    );
    return _fetch();
  }

  Future<List<TicketSummary>> _fetch() async {
    final client = ref.read(gatewayClientProvider);
    final tickets = <TicketSummary>[];
    var token = '';
    for (var page = 0; page < _maxPages; page++) {
      final response = await client.listMyTickets(pageToken: token);
      tickets.addAll(response.tickets);
      token = response.nextPageToken;
      if (token.isEmpty) break;
    }
    tickets.sort(
      (a, b) => b.updatedAt.toDateTime().compareTo(a.updatedAt.toDateTime()),
    );
    return tickets;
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
}
