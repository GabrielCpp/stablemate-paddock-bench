// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'article_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$ArticleViewState {

 Article get article; bool get rated; ArticleViewActions get actions;
/// Create a copy of ArticleViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$ArticleViewStateCopyWith<ArticleViewState> get copyWith => _$ArticleViewStateCopyWithImpl<ArticleViewState>(this as ArticleViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is ArticleViewState&&(identical(other.article, article) || other.article == article)&&(identical(other.rated, rated) || other.rated == rated)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,article,rated,actions);

@override
String toString() {
  return 'ArticleViewState(article: $article, rated: $rated, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $ArticleViewStateCopyWith<$Res>  {
  factory $ArticleViewStateCopyWith(ArticleViewState value, $Res Function(ArticleViewState) _then) = _$ArticleViewStateCopyWithImpl;
@useResult
$Res call({
 Article article, bool rated, ArticleViewActions actions
});




}
/// @nodoc
class _$ArticleViewStateCopyWithImpl<$Res>
    implements $ArticleViewStateCopyWith<$Res> {
  _$ArticleViewStateCopyWithImpl(this._self, this._then);

  final ArticleViewState _self;
  final $Res Function(ArticleViewState) _then;

/// Create a copy of ArticleViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? article = null,Object? rated = null,Object? actions = null,}) {
  return _then(_self.copyWith(
article: null == article ? _self.article : article // ignore: cast_nullable_to_non_nullable
as Article,rated: null == rated ? _self.rated : rated // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as ArticleViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [ArticleViewState].
extension ArticleViewStatePatterns on ArticleViewState {
/// A variant of `map` that fallback to returning `orElse`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _ArticleViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _ArticleViewState() when $default != null:
return $default(_that);case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// Callbacks receives the raw object, upcasted.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case final Subclass2 value:
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _ArticleViewState value)  $default,){
final _that = this;
switch (_that) {
case _ArticleViewState():
return $default(_that);case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `map` that fallback to returning `null`.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case final Subclass value:
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _ArticleViewState value)?  $default,){
final _that = this;
switch (_that) {
case _ArticleViewState() when $default != null:
return $default(_that);case _:
  return null;

}
}
/// A variant of `when` that fallback to an `orElse` callback.
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return orElse();
/// }
/// ```

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( Article article,  bool rated,  ArticleViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _ArticleViewState() when $default != null:
return $default(_that.article,_that.rated,_that.actions);case _:
  return orElse();

}
}
/// A `switch`-like method, using callbacks.
///
/// As opposed to `map`, this offers destructuring.
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case Subclass2(:final field2):
///     return ...;
/// }
/// ```

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( Article article,  bool rated,  ArticleViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _ArticleViewState():
return $default(_that.article,_that.rated,_that.actions);case _:
  throw StateError('Unexpected subclass');

}
}
/// A variant of `when` that fallback to returning `null`
///
/// It is equivalent to doing:
/// ```dart
/// switch (sealedClass) {
///   case Subclass(:final field):
///     return ...;
///   case _:
///     return null;
/// }
/// ```

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( Article article,  bool rated,  ArticleViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _ArticleViewState() when $default != null:
return $default(_that.article,_that.rated,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _ArticleViewState implements ArticleViewState {
  const _ArticleViewState({required this.article, this.rated = false, required this.actions});
  

@override final  Article article;
@override@JsonKey() final  bool rated;
@override final  ArticleViewActions actions;

/// Create a copy of ArticleViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$ArticleViewStateCopyWith<_ArticleViewState> get copyWith => __$ArticleViewStateCopyWithImpl<_ArticleViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _ArticleViewState&&(identical(other.article, article) || other.article == article)&&(identical(other.rated, rated) || other.rated == rated)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,article,rated,actions);

@override
String toString() {
  return 'ArticleViewState(article: $article, rated: $rated, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$ArticleViewStateCopyWith<$Res> implements $ArticleViewStateCopyWith<$Res> {
  factory _$ArticleViewStateCopyWith(_ArticleViewState value, $Res Function(_ArticleViewState) _then) = __$ArticleViewStateCopyWithImpl;
@override @useResult
$Res call({
 Article article, bool rated, ArticleViewActions actions
});




}
/// @nodoc
class __$ArticleViewStateCopyWithImpl<$Res>
    implements _$ArticleViewStateCopyWith<$Res> {
  __$ArticleViewStateCopyWithImpl(this._self, this._then);

  final _ArticleViewState _self;
  final $Res Function(_ArticleViewState) _then;

/// Create a copy of ArticleViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? article = null,Object? rated = null,Object? actions = null,}) {
  return _then(_ArticleViewState(
article: null == article ? _self.article : article // ignore: cast_nullable_to_non_nullable
as Article,rated: null == rated ? _self.rated : rated // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as ArticleViewActions,
  ));
}


}

// dart format on
