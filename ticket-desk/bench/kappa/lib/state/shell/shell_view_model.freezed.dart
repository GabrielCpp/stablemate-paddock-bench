// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'shell_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$ShellViewState {

 int get unreadCount;
/// Create a copy of ShellViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$ShellViewStateCopyWith<ShellViewState> get copyWith => _$ShellViewStateCopyWithImpl<ShellViewState>(this as ShellViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is ShellViewState&&(identical(other.unreadCount, unreadCount) || other.unreadCount == unreadCount));
}


@override
int get hashCode => Object.hash(runtimeType,unreadCount);

@override
String toString() {
  return 'ShellViewState(unreadCount: $unreadCount)';
}


}

/// @nodoc
abstract mixin class $ShellViewStateCopyWith<$Res>  {
  factory $ShellViewStateCopyWith(ShellViewState value, $Res Function(ShellViewState) _then) = _$ShellViewStateCopyWithImpl;
@useResult
$Res call({
 int unreadCount
});




}
/// @nodoc
class _$ShellViewStateCopyWithImpl<$Res>
    implements $ShellViewStateCopyWith<$Res> {
  _$ShellViewStateCopyWithImpl(this._self, this._then);

  final ShellViewState _self;
  final $Res Function(ShellViewState) _then;

/// Create a copy of ShellViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? unreadCount = null,}) {
  return _then(_self.copyWith(
unreadCount: null == unreadCount ? _self.unreadCount : unreadCount // ignore: cast_nullable_to_non_nullable
as int,
  ));
}

}


/// Adds pattern-matching-related methods to [ShellViewState].
extension ShellViewStatePatterns on ShellViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _ShellViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _ShellViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _ShellViewState value)  $default,){
final _that = this;
switch (_that) {
case _ShellViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _ShellViewState value)?  $default,){
final _that = this;
switch (_that) {
case _ShellViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( int unreadCount)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _ShellViewState() when $default != null:
return $default(_that.unreadCount);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( int unreadCount)  $default,) {final _that = this;
switch (_that) {
case _ShellViewState():
return $default(_that.unreadCount);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( int unreadCount)?  $default,) {final _that = this;
switch (_that) {
case _ShellViewState() when $default != null:
return $default(_that.unreadCount);case _:
  return null;

}
}

}

/// @nodoc


class _ShellViewState implements ShellViewState {
  const _ShellViewState({this.unreadCount = 0});
  

@override@JsonKey() final  int unreadCount;

/// Create a copy of ShellViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$ShellViewStateCopyWith<_ShellViewState> get copyWith => __$ShellViewStateCopyWithImpl<_ShellViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _ShellViewState&&(identical(other.unreadCount, unreadCount) || other.unreadCount == unreadCount));
}


@override
int get hashCode => Object.hash(runtimeType,unreadCount);

@override
String toString() {
  return 'ShellViewState(unreadCount: $unreadCount)';
}


}

/// @nodoc
abstract mixin class _$ShellViewStateCopyWith<$Res> implements $ShellViewStateCopyWith<$Res> {
  factory _$ShellViewStateCopyWith(_ShellViewState value, $Res Function(_ShellViewState) _then) = __$ShellViewStateCopyWithImpl;
@override @useResult
$Res call({
 int unreadCount
});




}
/// @nodoc
class __$ShellViewStateCopyWithImpl<$Res>
    implements _$ShellViewStateCopyWith<$Res> {
  __$ShellViewStateCopyWithImpl(this._self, this._then);

  final _ShellViewState _self;
  final $Res Function(_ShellViewState) _then;

/// Create a copy of ShellViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? unreadCount = null,}) {
  return _then(_ShellViewState(
unreadCount: null == unreadCount ? _self.unreadCount : unreadCount // ignore: cast_nullable_to_non_nullable
as int,
  ));
}


}

// dart format on
