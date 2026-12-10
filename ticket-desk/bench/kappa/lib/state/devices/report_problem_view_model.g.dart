// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'report_problem_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(ReportProblemViewModel)
const reportProblemViewModelProvider = ReportProblemViewModelFamily._();

final class ReportProblemViewModelProvider
    extends $NotifierProvider<ReportProblemViewModel, ReportProblemViewState> {
  const ReportProblemViewModelProvider._({
    required ReportProblemViewModelFamily super.from,
    required String super.argument,
  }) : super(
         retry: null,
         name: r'reportProblemViewModelProvider',
         isAutoDispose: true,
         dependencies: null,
         $allTransitiveDependencies: null,
       );

  @override
  String debugGetCreateSourceHash() => _$reportProblemViewModelHash();

  @override
  String toString() {
    return r'reportProblemViewModelProvider'
        ''
        '($argument)';
  }

  @$internal
  @override
  ReportProblemViewModel create() => ReportProblemViewModel();

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(ReportProblemViewState value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<ReportProblemViewState>(value),
    );
  }

  @override
  bool operator ==(Object other) {
    return other is ReportProblemViewModelProvider &&
        other.argument == argument;
  }

  @override
  int get hashCode {
    return argument.hashCode;
  }
}

String _$reportProblemViewModelHash() =>
    r'e2b9674468ef558d3339eaefc7badaf9efa741f9';

final class ReportProblemViewModelFamily extends $Family
    with
        $ClassFamilyOverride<
          ReportProblemViewModel,
          ReportProblemViewState,
          ReportProblemViewState,
          ReportProblemViewState,
          String
        > {
  const ReportProblemViewModelFamily._()
    : super(
        retry: null,
        name: r'reportProblemViewModelProvider',
        dependencies: null,
        $allTransitiveDependencies: null,
        isAutoDispose: true,
      );

  ReportProblemViewModelProvider call(String assetId) =>
      ReportProblemViewModelProvider._(argument: assetId, from: this);

  @override
  String toString() => r'reportProblemViewModelProvider';
}

abstract class _$ReportProblemViewModel
    extends $Notifier<ReportProblemViewState> {
  late final _$args = ref.$arg as String;
  String get assetId => _$args;

  ReportProblemViewState build(String assetId);
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build(_$args);
    final ref =
        this.ref as $Ref<ReportProblemViewState, ReportProblemViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<ReportProblemViewState, ReportProblemViewState>,
              ReportProblemViewState,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
