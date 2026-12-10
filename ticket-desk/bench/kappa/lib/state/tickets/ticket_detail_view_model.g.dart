// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'ticket_detail_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(TicketDetailViewModel)
const ticketDetailViewModelProvider = TicketDetailViewModelFamily._();

final class TicketDetailViewModelProvider
    extends
        $AsyncNotifierProvider<TicketDetailViewModel, TicketDetailViewState> {
  const TicketDetailViewModelProvider._({
    required TicketDetailViewModelFamily super.from,
    required String super.argument,
  }) : super(
         retry: null,
         name: r'ticketDetailViewModelProvider',
         isAutoDispose: true,
         dependencies: null,
         $allTransitiveDependencies: null,
       );

  @override
  String debugGetCreateSourceHash() => _$ticketDetailViewModelHash();

  @override
  String toString() {
    return r'ticketDetailViewModelProvider'
        ''
        '($argument)';
  }

  @$internal
  @override
  TicketDetailViewModel create() => TicketDetailViewModel();

  @override
  bool operator ==(Object other) {
    return other is TicketDetailViewModelProvider && other.argument == argument;
  }

  @override
  int get hashCode {
    return argument.hashCode;
  }
}

String _$ticketDetailViewModelHash() =>
    r'46cedb71e5d61968f17d14dbd74c8ce0423b8a96';

final class TicketDetailViewModelFamily extends $Family
    with
        $ClassFamilyOverride<
          TicketDetailViewModel,
          AsyncValue<TicketDetailViewState>,
          TicketDetailViewState,
          FutureOr<TicketDetailViewState>,
          String
        > {
  const TicketDetailViewModelFamily._()
    : super(
        retry: null,
        name: r'ticketDetailViewModelProvider',
        dependencies: null,
        $allTransitiveDependencies: null,
        isAutoDispose: true,
      );

  TicketDetailViewModelProvider call(String ticketId) =>
      TicketDetailViewModelProvider._(argument: ticketId, from: this);

  @override
  String toString() => r'ticketDetailViewModelProvider';
}

abstract class _$TicketDetailViewModel
    extends $AsyncNotifier<TicketDetailViewState> {
  late final _$args = ref.$arg as String;
  String get ticketId => _$args;

  FutureOr<TicketDetailViewState> build(String ticketId);
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build(_$args);
    final ref =
        this.ref
            as $Ref<AsyncValue<TicketDetailViewState>, TicketDetailViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<
                AsyncValue<TicketDetailViewState>,
                TicketDetailViewState
              >,
              AsyncValue<TicketDetailViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
