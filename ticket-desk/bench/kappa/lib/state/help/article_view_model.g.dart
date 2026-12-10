// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'article_view_model.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(ArticleViewModel)
const articleViewModelProvider = ArticleViewModelFamily._();

final class ArticleViewModelProvider
    extends $AsyncNotifierProvider<ArticleViewModel, ArticleViewState> {
  const ArticleViewModelProvider._({
    required ArticleViewModelFamily super.from,
    required String super.argument,
  }) : super(
         retry: null,
         name: r'articleViewModelProvider',
         isAutoDispose: true,
         dependencies: null,
         $allTransitiveDependencies: null,
       );

  @override
  String debugGetCreateSourceHash() => _$articleViewModelHash();

  @override
  String toString() {
    return r'articleViewModelProvider'
        ''
        '($argument)';
  }

  @$internal
  @override
  ArticleViewModel create() => ArticleViewModel();

  @override
  bool operator ==(Object other) {
    return other is ArticleViewModelProvider && other.argument == argument;
  }

  @override
  int get hashCode {
    return argument.hashCode;
  }
}

String _$articleViewModelHash() => r'ce81db8c63153b1dadb07a530c11724bbde133bb';

final class ArticleViewModelFamily extends $Family
    with
        $ClassFamilyOverride<
          ArticleViewModel,
          AsyncValue<ArticleViewState>,
          ArticleViewState,
          FutureOr<ArticleViewState>,
          String
        > {
  const ArticleViewModelFamily._()
    : super(
        retry: null,
        name: r'articleViewModelProvider',
        dependencies: null,
        $allTransitiveDependencies: null,
        isAutoDispose: true,
      );

  ArticleViewModelProvider call(String articleId) =>
      ArticleViewModelProvider._(argument: articleId, from: this);

  @override
  String toString() => r'articleViewModelProvider';
}

abstract class _$ArticleViewModel extends $AsyncNotifier<ArticleViewState> {
  late final _$args = ref.$arg as String;
  String get articleId => _$args;

  FutureOr<ArticleViewState> build(String articleId);
  @$mustCallSuper
  @override
  void runBuild() {
    final created = build(_$args);
    final ref =
        this.ref as $Ref<AsyncValue<ArticleViewState>, ArticleViewState>;
    final element =
        ref.element
            as $ClassProviderElement<
              AnyNotifier<AsyncValue<ArticleViewState>, ArticleViewState>,
              AsyncValue<ArticleViewState>,
              Object?,
              Object?
            >;
    element.handleValue(ref, created);
  }
}
