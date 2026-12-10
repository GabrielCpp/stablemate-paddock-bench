// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'ticket_detail_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$TicketDetailViewState {

 GetTicketDetailResponse get detail; TicketDetailViewActions get actions;
/// Create a copy of TicketDetailViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$TicketDetailViewStateCopyWith<TicketDetailViewState> get copyWith => _$TicketDetailViewStateCopyWithImpl<TicketDetailViewState>(this as TicketDetailViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is TicketDetailViewState&&(identical(other.detail, detail) || other.detail == detail)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,detail,actions);

@override
String toString() {
  return 'TicketDetailViewState(detail: $detail, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $TicketDetailViewStateCopyWith<$Res>  {
  factory $TicketDetailViewStateCopyWith(TicketDetailViewState value, $Res Function(TicketDetailViewState) _then) = _$TicketDetailViewStateCopyWithImpl;
@useResult
$Res call({
 GetTicketDetailResponse detail, TicketDetailViewActions actions
});




}
/// @nodoc
class _$TicketDetailViewStateCopyWithImpl<$Res>
    implements $TicketDetailViewStateCopyWith<$Res> {
  _$TicketDetailViewStateCopyWithImpl(this._self, this._then);

  final TicketDetailViewState _self;
  final $Res Function(TicketDetailViewState) _then;

/// Create a copy of TicketDetailViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? detail = null,Object? actions = null,}) {
  return _then(_self.copyWith(
detail: null == detail ? _self.detail : detail // ignore: cast_nullable_to_non_nullable
as GetTicketDetailResponse,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as TicketDetailViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [TicketDetailViewState].
extension TicketDetailViewStatePatterns on TicketDetailViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _TicketDetailViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _TicketDetailViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _TicketDetailViewState value)  $default,){
final _that = this;
switch (_that) {
case _TicketDetailViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _TicketDetailViewState value)?  $default,){
final _that = this;
switch (_that) {
case _TicketDetailViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( GetTicketDetailResponse detail,  TicketDetailViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _TicketDetailViewState() when $default != null:
return $default(_that.detail,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( GetTicketDetailResponse detail,  TicketDetailViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _TicketDetailViewState():
return $default(_that.detail,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( GetTicketDetailResponse detail,  TicketDetailViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _TicketDetailViewState() when $default != null:
return $default(_that.detail,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _TicketDetailViewState implements TicketDetailViewState {
  const _TicketDetailViewState({required this.detail, required this.actions});
  

@override final  GetTicketDetailResponse detail;
@override final  TicketDetailViewActions actions;

/// Create a copy of TicketDetailViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$TicketDetailViewStateCopyWith<_TicketDetailViewState> get copyWith => __$TicketDetailViewStateCopyWithImpl<_TicketDetailViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _TicketDetailViewState&&(identical(other.detail, detail) || other.detail == detail)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,detail,actions);

@override
String toString() {
  return 'TicketDetailViewState(detail: $detail, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$TicketDetailViewStateCopyWith<$Res> implements $TicketDetailViewStateCopyWith<$Res> {
  factory _$TicketDetailViewStateCopyWith(_TicketDetailViewState value, $Res Function(_TicketDetailViewState) _then) = __$TicketDetailViewStateCopyWithImpl;
@override @useResult
$Res call({
 GetTicketDetailResponse detail, TicketDetailViewActions actions
});




}
/// @nodoc
class __$TicketDetailViewStateCopyWithImpl<$Res>
    implements _$TicketDetailViewStateCopyWith<$Res> {
  __$TicketDetailViewStateCopyWithImpl(this._self, this._then);

  final _TicketDetailViewState _self;
  final $Res Function(_TicketDetailViewState) _then;

/// Create a copy of TicketDetailViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? detail = null,Object? actions = null,}) {
  return _then(_TicketDetailViewState(
detail: null == detail ? _self.detail : detail // ignore: cast_nullable_to_non_nullable
as GetTicketDetailResponse,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as TicketDetailViewActions,
  ));
}


}

// dart format on
