import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import 'tickets_store.dart';

part 'ticket_list_view_model.freezed.dart';
part 'ticket_list_view_model.g.dart';

@freezed
abstract class TicketListViewState with _$TicketListViewState {
  const factory TicketListViewState({
    @Default([]) List<TicketSummary> tickets,
    @Default(true) bool newestFirst,
    required TicketListViewActions actions,
  }) = _TicketListViewState;
}

class TicketListViewActions {
  const TicketListViewActions({
    required this.refresh,
    required this.toggleSort,
  });

  final Future<void> Function() refresh;
  final void Function() toggleSort;
}

@riverpod
class TicketListViewModel extends _$TicketListViewModel {
  late final TicketListViewActions _actions = TicketListViewActions(
    refresh: refresh,
    toggleSort: toggleSort,
  );

  @override
  Future<TicketListViewState> build() async {
    final newestFirst = _sortOrder == TicketSortOrder.newestFirst;
    final tickets = await _tickets;
    return TicketListViewState(
      tickets: newestFirst ? tickets : tickets.reversed.toList(),
      newestFirst: newestFirst,
      actions: _actions,
    );
  }

  TicketSortOrder get _sortOrder => ref.watch(ticketSortStoreProvider);

  Future<List<TicketSummary>> get _tickets {
    return ref.watch(ticketsStoreProvider.future);
  }

  TicketsStore get _ticketsStore => ref.read(ticketsStoreProvider.notifier);

  TicketSortStore get _sortStore => ref.read(ticketSortStoreProvider.notifier);

  Future<void> refresh() => _ticketsStore.refresh();

  void toggleSort() => _sortStore.toggle();
}
