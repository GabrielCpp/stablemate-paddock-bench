// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'ticket_detail_store.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(TicketDetailStore)
const ticketDetailStoreProvider = TicketDetailStoreFamily._();

final class TicketDetailStoreProvider
    extends $AsyncNotifierProvider<TicketDetailStore, GetTicketDetailResponse> {
  const TicketDetailStoreProvider._({
    required TicketDetailStoreFamily super.from,
    required String super.argument,
  }) : super(
         retry: null,
         name: r'ticketDetailStoreProvider',
         isAutoDispose: true,
         dependencies: null,
         $allTransitiveDependencies: null,
       );

  @override
  String debugGetCreateSourceHash() => _$ticketDetailStoreHash();

  @override
  String toString() {
    return r'ticketDetailStoreProvider'
        ''
        '($argument)';
  }

  @$internal
  @override
  TicketDetailStore create() => TicketDetailStore();

  @override
  bool operator ==(Object other) {
    return other is TicketDetailStoreProvider && other.argument == argument;
  }

  @override
  int get hashCode {
    return argument.hashCode;
  }
}

String _$ticketDetailStoreHash() => r'09530ddfdf13ef5e50d8eaabd8800a6a4b92b161';

final class TicketDetailStoreFamily extends $Family
    with
        $ClassFamilyOverride<
          TicketDetailStore,
          AsyncValue<GetTicketDetailResponse>,
          GetTicketDetailResponse,
          FutureOr<GetTicketDetailResponse>,
          String
        > {
  const TicketDetailStoreFamily._()
    : super(
        retry: null,
        name: r'ticketDetailStoreProvider',
        dependencies: null,
        $allTransitiveDependencies: null,
        isAutoDispose: true,
      );

  TicketDetailStoreProvider call(String ticketId) =>
      TicketDetailStoreProvider._(argument: ticketId, from: this);

  @override
  String toString() => r'ticketDetailStoreProvider';
}

abstract class _$TicketDetailStore
    extends $AsyncNotifier<GetTicketDetailResponse> {
  late final _$args = ref.$arg as String;
  String get ticketId => _$args;

  FutureOr<GetTicketDetailResponse> build(String ticketId);
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build(_$args);
    final ref =
        this.ref
            as $Ref<
              AsyncValue<GetTicketDetailResponse>,
              GetTicketDetailResponse
            >;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<
                AsyncValue<GetTicketDetailResponse>,
                GetTicketDetailResponse
              >,
              AsyncValue<GetTicketDetailResponse>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
