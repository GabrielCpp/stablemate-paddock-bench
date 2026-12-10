// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'ticket_list_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(TicketListViewModel)
const ticketListViewModelProvider = TicketListViewModelProvider._();

final class TicketListViewModelProvider
    extends $AsyncNotifierProvider<TicketListViewModel, TicketListViewState> {
  const TicketListViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'ticketListViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$ticketListViewModelHash();

  @$internal
  @override
  TicketListViewModel create() => TicketListViewModel();
}

String _$ticketListViewModelHash() =>
    r'73546469406b1048899c1b7ff02b04fe67adbc87';

abstract class _$TicketListViewModel
    extends $AsyncNotifier<TicketListViewState> {
  FutureOr<TicketListViewState> build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref =
        this.ref as $Ref<AsyncValue<TicketListViewState>, TicketListViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<TicketListViewState>, TicketListViewState>,
              AsyncValue<TicketListViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
