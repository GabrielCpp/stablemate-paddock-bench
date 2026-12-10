// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'new_ticket_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(NewTicketViewModel)
const newTicketViewModelProvider = NewTicketViewModelProvider._();

final class NewTicketViewModelProvider
    extends $NotifierProvider<NewTicketViewModel, NewTicketViewState> {
  const NewTicketViewModelProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'newTicketViewModelProvider',
        isAutoDispose: true,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$newTicketViewModelHash();

  @$internal
  @override
  NewTicketViewModel create() => NewTicketViewModel();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(NewTicketViewState value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<NewTicketViewState>(value),
    );
  }
}

String _$newTicketViewModelHash() =>
    r'da92314a97a21a926b06181ef6000b293beefa18';

abstract class _$NewTicketViewModel extends $Notifier<NewTicketViewState> {
  NewTicketViewState build();
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build();
    final ref = this.ref as $Ref<NewTicketViewState, NewTicketViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<NewTicketViewState, NewTicketViewState>,
              NewTicketViewState,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
