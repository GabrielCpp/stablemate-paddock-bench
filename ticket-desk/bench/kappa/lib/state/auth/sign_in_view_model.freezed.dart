// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'sign_in_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$SignInViewState {

 bool get isSubmitting; String get submitError; SignInViewActions get actions;
/// Create a copy of SignInViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$SignInViewStateCopyWith<SignInViewState> get copyWith => _$SignInViewStateCopyWithImpl<SignInViewState>(this as SignInViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is SignInViewState&&(identical(other.isSubmitting, isSubmitting) || other.isSubmitting == isSubmitting)&&(identical(other.submitError, submitError) || other.submitError == submitError)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,isSubmitting,submitError,actions);

@override
String toString() {
  return 'SignInViewState(isSubmitting: $isSubmitting, submitError: $submitError, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $SignInViewStateCopyWith<$Res>  {
  factory $SignInViewStateCopyWith(SignInViewState value, $Res Function(SignInViewState) _then) = _$SignInViewStateCopyWithImpl;
@useResult
$Res call({
 bool isSubmitting, String submitError, SignInViewActions actions
});




}
/// @nodoc
class _$SignInViewStateCopyWithImpl<$Res>
    implements $SignInViewStateCopyWith<$Res> {
  _$SignInViewStateCopyWithImpl(this._self, this._then);

  final SignInViewState _self;
  final $Res Function(SignInViewState) _then;

/// Create a copy of SignInViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? isSubmitting = null,Object? submitError = null,Object? actions = null,}) {
  return _then(_self.copyWith(
isSubmitting: null == isSubmitting ? _self.isSubmitting : isSubmitting // ignore: cast_nullable_to_non_nullable
as bool,submitError: null == submitError ? _self.submitError : submitError // ignore: cast_nullable_to_non_nullable
as String,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as SignInViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [SignInViewState].
extension SignInViewStatePatterns on SignInViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _SignInViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _SignInViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _SignInViewState value)  $default,){
final _that = this;
switch (_that) {
case _SignInViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _SignInViewState value)?  $default,){
final _that = this;
switch (_that) {
case _SignInViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( bool isSubmitting,  String submitError,  SignInViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _SignInViewState() when $default != null:
return $default(_that.isSubmitting,_that.submitError,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( bool isSubmitting,  String submitError,  SignInViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _SignInViewState():
return $default(_that.isSubmitting,_that.submitError,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( bool isSubmitting,  String submitError,  SignInViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _SignInViewState() when $default != null:
return $default(_that.isSubmitting,_that.submitError,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _SignInViewState implements SignInViewState {
  const _SignInViewState({this.isSubmitting = false, this.submitError = '', required this.actions});
  

@override@JsonKey() final  bool isSubmitting;
@override@JsonKey() final  String submitError;
@override final  SignInViewActions actions;

/// Create a copy of SignInViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$SignInViewStateCopyWith<_SignInViewState> get copyWith => __$SignInViewStateCopyWithImpl<_SignInViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _SignInViewState&&(identical(other.isSubmitting, isSubmitting) || other.isSubmitting == isSubmitting)&&(identical(other.submitError, submitError) || other.submitError == submitError)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,isSubmitting,submitError,actions);

@override
String toString() {
  return 'SignInViewState(isSubmitting: $isSubmitting, submitError: $submitError, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$SignInViewStateCopyWith<$Res> implements $SignInViewStateCopyWith<$Res> {
  factory _$SignInViewStateCopyWith(_SignInViewState value, $Res Function(_SignInViewState) _then) = __$SignInViewStateCopyWithImpl;
@override @useResult
$Res call({
 bool isSubmitting, String submitError, SignInViewActions actions
});




}
/// @nodoc
class __$SignInViewStateCopyWithImpl<$Res>
    implements _$SignInViewStateCopyWith<$Res> {
  __$SignInViewStateCopyWithImpl(this._self, this._then);

  final _SignInViewState _self;
  final $Res Function(_SignInViewState) _then;

/// Create a copy of SignInViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? isSubmitting = null,Object? submitError = null,Object? actions = null,}) {
  return _then(_SignInViewState(
isSubmitting: null == isSubmitting ? _self.isSubmitting : isSubmitting // ignore: cast_nullable_to_non_nullable
as bool,submitError: null == submitError ? _self.submitError : submitError // ignore: cast_nullable_to_non_nullable
as String,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as SignInViewActions,
  ));
}


}

// dart format on
