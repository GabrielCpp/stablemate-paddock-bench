// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'help_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$HelpViewState {

 String get query; List<ArticleSummary> get articles; bool get isSearching; HelpViewActions get actions;
/// Create a copy of HelpViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$HelpViewStateCopyWith<HelpViewState> get copyWith => _$HelpViewStateCopyWithImpl<HelpViewState>(this as HelpViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is HelpViewState&&(identical(other.query, query) || other.query == query)&&const DeepCollectionEquality().equals(other.articles, articles)&&(identical(other.isSearching, isSearching) || other.isSearching == isSearching)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,query,const DeepCollectionEquality().hash(articles),isSearching,actions);

@override
String toString() {
  return 'HelpViewState(query: $query, articles: $articles, isSearching: $isSearching, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $HelpViewStateCopyWith<$Res>  {
  factory $HelpViewStateCopyWith(HelpViewState value, $Res Function(HelpViewState) _then) = _$HelpViewStateCopyWithImpl;
@useResult
$Res call({
 String query, List<ArticleSummary> articles, bool isSearching, HelpViewActions actions
});




}
/// @nodoc
class _$HelpViewStateCopyWithImpl<$Res>
    implements $HelpViewStateCopyWith<$Res> {
  _$HelpViewStateCopyWithImpl(this._self, this._then);

  final HelpViewState _self;
  final $Res Function(HelpViewState) _then;

/// Create a copy of HelpViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? query = null,Object? articles = null,Object? isSearching = null,Object? actions = null,}) {
  return _then(_self.copyWith(
query: null == query ? _self.query : query // ignore: cast_nullable_to_non_nullable
as String,articles: null == articles ? _self.articles : articles // ignore: cast_nullable_to_non_nullable
as List<ArticleSummary>,isSearching: null == isSearching ? _self.isSearching : isSearching // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as HelpViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [HelpViewState].
extension HelpViewStatePatterns on HelpViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _HelpViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _HelpViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _HelpViewState value)  $default,){
final _that = this;
switch (_that) {
case _HelpViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _HelpViewState value)?  $default,){
final _that = this;
switch (_that) {
case _HelpViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String query,  List<ArticleSummary> articles,  bool isSearching,  HelpViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _HelpViewState() when $default != null:
return $default(_that.query,_that.articles,_that.isSearching,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String query,  List<ArticleSummary> articles,  bool isSearching,  HelpViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _HelpViewState():
return $default(_that.query,_that.articles,_that.isSearching,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String query,  List<ArticleSummary> articles,  bool isSearching,  HelpViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _HelpViewState() when $default != null:
return $default(_that.query,_that.articles,_that.isSearching,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _HelpViewState implements HelpViewState {
  const _HelpViewState({this.query = '', final  List<ArticleSummary> articles = const [], this.isSearching = false, required this.actions}): _articles = articles;
  

@override@JsonKey() final  String query;
 final  List<ArticleSummary> _articles;
@override@JsonKey() List<ArticleSummary> get articles {
  if (_articles is EqualUnmodifiableListView) return _articles;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_articles);
}

@override@JsonKey() final  bool isSearching;
@override final  HelpViewActions actions;

/// Create a copy of HelpViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$HelpViewStateCopyWith<_HelpViewState> get copyWith => __$HelpViewStateCopyWithImpl<_HelpViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _HelpViewState&&(identical(other.query, query) || other.query == query)&&const DeepCollectionEquality().equals(other._articles, _articles)&&(identical(other.isSearching, isSearching) || other.isSearching == isSearching)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,query,const DeepCollectionEquality().hash(_articles),isSearching,actions);

@override
String toString() {
  return 'HelpViewState(query: $query, articles: $articles, isSearching: $isSearching, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$HelpViewStateCopyWith<$Res> implements $HelpViewStateCopyWith<$Res> {
  factory _$HelpViewStateCopyWith(_HelpViewState value, $Res Function(_HelpViewState) _then) = __$HelpViewStateCopyWithImpl;
@override @useResult
$Res call({
 String query, List<ArticleSummary> articles, bool isSearching, HelpViewActions actions
});




}
/// @nodoc
class __$HelpViewStateCopyWithImpl<$Res>
    implements _$HelpViewStateCopyWith<$Res> {
  __$HelpViewStateCopyWithImpl(this._self, this._then);

  final _HelpViewState _self;
  final $Res Function(_HelpViewState) _then;

/// Create a copy of HelpViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? query = null,Object? articles = null,Object? isSearching = null,Object? actions = null,}) {
  return _then(_HelpViewState(
query: null == query ? _self.query : query // ignore: cast_nullable_to_non_nullable
as String,articles: null == articles ? _self._articles : articles // ignore: cast_nullable_to_non_nullable
as List<ArticleSummary>,isSearching: null == isSearching ? _self.isSearching : isSearching // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as HelpViewActions,
  ));
}


}

// dart format on
