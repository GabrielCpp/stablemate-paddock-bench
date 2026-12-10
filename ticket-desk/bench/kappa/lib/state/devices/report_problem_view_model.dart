import 'package:freezed_annotation/freezed_annotation.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';
import '../tickets/tickets_store.dart';

part 'report_problem_view_model.freezed.dart';
part 'report_problem_view_model.g.dart';

@freezed
abstract class ReportProblemViewState with _$ReportProblemViewState {
  const ReportProblemViewState._();

  const factory ReportProblemViewState({
    @Default('') String title,
    @Default('') String description,
    @Default(false) bool hasChanges,
    @Default(false) bool isSubmitting,
    required ReportProblemViewActions actions,
  }) = _ReportProblemViewState;

  bool get titleMissing => title.trim().isEmpty;

  bool get descriptionMissing => description.trim().isEmpty;
}

class ReportProblemViewActions {
  const ReportProblemViewActions({
    required this.updateTitle,
    required this.updateDescription,
    required this.submit,
  });

  final void Function(String value) updateTitle;
  final void Function(String value) updateDescription;
  final Future<String?> Function() submit;
}

@riverpod
class ReportProblemViewModel extends _$ReportProblemViewModel {
  late final ReportProblemViewActions _actions = ReportProblemViewActions(
    updateTitle: updateTitle,
    updateDescription: updateDescription,
    submit: submit,
  );

  @override
  ReportProblemViewState build(String assetId) {
    return ReportProblemViewState(actions: _actions);
  }

  GatewayClient get _client => ref.read(gatewayClientProvider);

  void updateTitle(String value) {
    state = state.copyWith(title: value, hasChanges: true);
  }

  void updateDescription(String value) {
    state = state.copyWith(description: value, hasChanges: true);
  }

  Future<String?> submit() async {
    state = state.copyWith(hasChanges: true);
    if (state.titleMissing || state.descriptionMissing) return null;
    state = state.copyWith(isSubmitting: true);
    try {
      final ticket = await _client.reportAssetProblem(
        ReportAssetProblemRequest(
          assetId: assetId,
          title: state.title.trim(),
          description: state.description.trim(),
        ),
      );
      ref.invalidate(ticketsStoreProvider);
      return ticket.id;
    } finally {
      if (ref.mounted) state = state.copyWith(isSubmitting: false);
    }
  }
}
