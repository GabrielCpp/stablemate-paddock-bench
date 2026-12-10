// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'report_problem_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$ReportProblemViewState {

 String get title; String get description; bool get hasChanges; bool get isSubmitting; ReportProblemViewActions get actions;
/// Create a copy of ReportProblemViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$ReportProblemViewStateCopyWith<ReportProblemViewState> get copyWith => _$ReportProblemViewStateCopyWithImpl<ReportProblemViewState>(this as ReportProblemViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is ReportProblemViewState&&(identical(other.title, title) || other.title == title)&&(identical(other.description, description) || other.description == description)&&(identical(other.hasChanges, hasChanges) || other.hasChanges == hasChanges)&&(identical(other.isSubmitting, isSubmitting) || other.isSubmitting == isSubmitting)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,title,description,hasChanges,isSubmitting,actions);

@override
String toString() {
  return 'ReportProblemViewState(title: $title, description: $description, hasChanges: $hasChanges, isSubmitting: $isSubmitting, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $ReportProblemViewStateCopyWith<$Res>  {
  factory $ReportProblemViewStateCopyWith(ReportProblemViewState value, $Res Function(ReportProblemViewState) _then) = _$ReportProblemViewStateCopyWithImpl;
@useResult
$Res call({
 String title, String description, bool hasChanges, bool isSubmitting, ReportProblemViewActions actions
});




}
/// @nodoc
class _$ReportProblemViewStateCopyWithImpl<$Res>
    implements $ReportProblemViewStateCopyWith<$Res> {
  _$ReportProblemViewStateCopyWithImpl(this._self, this._then);

  final ReportProblemViewState _self;
  final $Res Function(ReportProblemViewState) _then;

/// Create a copy of ReportProblemViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? title = null,Object? description = null,Object? hasChanges = null,Object? isSubmitting = null,Object? actions = null,}) {
  return _then(_self.copyWith(
title: null == title ? _self.title : title // ignore: cast_nullable_to_non_nullable
as String,description: null == description ? _self.description : description // ignore: cast_nullable_to_non_nullable
as String,hasChanges: null == hasChanges ? _self.hasChanges : hasChanges // ignore: cast_nullable_to_non_nullable
as bool,isSubmitting: null == isSubmitting ? _self.isSubmitting : isSubmitting // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as ReportProblemViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [ReportProblemViewState].
extension ReportProblemViewStatePatterns on ReportProblemViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _ReportProblemViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _ReportProblemViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _ReportProblemViewState value)  $default,){
final _that = this;
switch (_that) {
case _ReportProblemViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _ReportProblemViewState value)?  $default,){
final _that = this;
switch (_that) {
case _ReportProblemViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String title,  String description,  bool hasChanges,  bool isSubmitting,  ReportProblemViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _ReportProblemViewState() when $default != null:
return $default(_that.title,_that.description,_that.hasChanges,_that.isSubmitting,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String title,  String description,  bool hasChanges,  bool isSubmitting,  ReportProblemViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _ReportProblemViewState():
return $default(_that.title,_that.description,_that.hasChanges,_that.isSubmitting,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String title,  String description,  bool hasChanges,  bool isSubmitting,  ReportProblemViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _ReportProblemViewState() when $default != null:
return $default(_that.title,_that.description,_that.hasChanges,_that.isSubmitting,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _ReportProblemViewState extends ReportProblemViewState {
  const _ReportProblemViewState({this.title = '', this.description = '', this.hasChanges = false, this.isSubmitting = false, required this.actions}): super._();
  

@override@JsonKey() final  String title;
@override@JsonKey() final  String description;
@override@JsonKey() final  bool hasChanges;
@override@JsonKey() final  bool isSubmitting;
@override final  ReportProblemViewActions actions;

/// Create a copy of ReportProblemViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$ReportProblemViewStateCopyWith<_ReportProblemViewState> get copyWith => __$ReportProblemViewStateCopyWithImpl<_ReportProblemViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _ReportProblemViewState&&(identical(other.title, title) || other.title == title)&&(identical(other.description, description) || other.description == description)&&(identical(other.hasChanges, hasChanges) || other.hasChanges == hasChanges)&&(identical(other.isSubmitting, isSubmitting) || other.isSubmitting == isSubmitting)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,title,description,hasChanges,isSubmitting,actions);

@override
String toString() {
  return 'ReportProblemViewState(title: $title, description: $description, hasChanges: $hasChanges, isSubmitting: $isSubmitting, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$ReportProblemViewStateCopyWith<$Res> implements $ReportProblemViewStateCopyWith<$Res> {
  factory _$ReportProblemViewStateCopyWith(_ReportProblemViewState value, $Res Function(_ReportProblemViewState) _then) = __$ReportProblemViewStateCopyWithImpl;
@override @useResult
$Res call({
 String title, String description, bool hasChanges, bool isSubmitting, ReportProblemViewActions actions
});




}
/// @nodoc
class __$ReportProblemViewStateCopyWithImpl<$Res>
    implements _$ReportProblemViewStateCopyWith<$Res> {
  __$ReportProblemViewStateCopyWithImpl(this._self, this._then);

  final _ReportProblemViewState _self;
  final $Res Function(_ReportProblemViewState) _then;

/// Create a copy of ReportProblemViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? title = null,Object? description = null,Object? hasChanges = null,Object? isSubmitting = null,Object? actions = null,}) {
  return _then(_ReportProblemViewState(
title: null == title ? _self.title : title // ignore: cast_nullable_to_non_nullable
as String,description: null == description ? _self.description : description // ignore: cast_nullable_to_non_nullable
as String,hasChanges: null == hasChanges ? _self.hasChanges : hasChanges // ignore: cast_nullable_to_non_nullable
as bool,isSubmitting: null == isSubmitting ? _self.isSubmitting : isSubmitting // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as ReportProblemViewActions,
  ));
}


}

// dart format on
