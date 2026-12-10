// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'tickets_store.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(TicketSortStore)
const ticketSortStoreProvider = TicketSortStoreProvider._();

final class TicketSortStoreProvider
    extends $NotifierProvider<TicketSortStore, TicketSortOrder> {
  const TicketSortStoreProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'ticketSortStoreProvider',
        isAutoDispose: false,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$ticketSortStoreHash();

  @$internal
  @override
  TicketSortStore create() => TicketSortStore();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(TicketSortOrder value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<TicketSortOrder>(value),
    );
  }
}

String _$ticketSortStoreHash() => r'0118cb06d1c620d62f30d46b3f851cf63c262cec';

abstract class _$TicketSortStore extends $Notifier<TicketSortOrder> {
  TicketSortOrder build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<TicketSortOrder, TicketSortOrder>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<TicketSortOrder, TicketSortOrder>,
              TicketSortOrder,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}

@ProviderFor(TicketsStore)
const ticketsStoreProvider = TicketsStoreProvider._();

final class TicketsStoreProvider
    extends $AsyncNotifierProvider<TicketsStore, List<TicketSummary>> {
  const TicketsStoreProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'ticketsStoreProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$ticketsStoreHash();

  @$internal
  @override
  TicketsStore create() => TicketsStore();
}

String _$ticketsStoreHash() => r'648655ad22605c0d0265871eb85f596233f38444';

abstract class _$TicketsStore extends $AsyncNotifier<List<TicketSummary>> {
  FutureOr<List<TicketSummary>> build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref =
        this.ref as $Ref<AsyncValue<List<TicketSummary>>, List<TicketSummary>>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<List<TicketSummary>>, List<TicketSummary>>,
              AsyncValue<List<TicketSummary>>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
