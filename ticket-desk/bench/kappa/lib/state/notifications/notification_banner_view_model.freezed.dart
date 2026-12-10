// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'notification_banner_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$NotificationBannerViewState {

 api.InboxItem? get current; NotificationBannerViewActions get actions;
/// Create a copy of NotificationBannerViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$NotificationBannerViewStateCopyWith<NotificationBannerViewState> get copyWith => _$NotificationBannerViewStateCopyWithImpl<NotificationBannerViewState>(this as NotificationBannerViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is NotificationBannerViewState&&(identical(other.current, current) || other.current == current)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,current,actions);

@override
String toString() {
  return 'NotificationBannerViewState(current: $current, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $NotificationBannerViewStateCopyWith<$Res>  {
  factory $NotificationBannerViewStateCopyWith(NotificationBannerViewState value, $Res Function(NotificationBannerViewState) _then) = _$NotificationBannerViewStateCopyWithImpl;
@useResult
$Res call({
 api.InboxItem? current, NotificationBannerViewActions actions
});




}
/// @nodoc
class _$NotificationBannerViewStateCopyWithImpl<$Res>
    implements $NotificationBannerViewStateCopyWith<$Res> {
  _$NotificationBannerViewStateCopyWithImpl(this._self, this._then);

  final NotificationBannerViewState _self;
  final $Res Function(NotificationBannerViewState) _then;

/// Create a copy of NotificationBannerViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? current = freezed,Object? actions = null,}) {
  return _then(_self.copyWith(
current: freezed == current ? _self.current : current // ignore: cast_nullable_to_non_nullable
as api.InboxItem?,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as NotificationBannerViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [NotificationBannerViewState].
extension NotificationBannerViewStatePatterns on NotificationBannerViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _NotificationBannerViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _NotificationBannerViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _NotificationBannerViewState value)  $default,){
final _that = this;
switch (_that) {
case _NotificationBannerViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _NotificationBannerViewState value)?  $default,){
final _that = this;
switch (_that) {
case _NotificationBannerViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( api.InboxItem? current,  NotificationBannerViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _NotificationBannerViewState() when $default != null:
return $default(_that.current,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( api.InboxItem? current,  NotificationBannerViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _NotificationBannerViewState():
return $default(_that.current,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( api.InboxItem? current,  NotificationBannerViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _NotificationBannerViewState() when $default != null:
return $default(_that.current,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _NotificationBannerViewState implements NotificationBannerViewState {
  const _NotificationBannerViewState({this.current, required this.actions});
  

@override final  api.InboxItem? current;
@override final  NotificationBannerViewActions actions;

/// Create a copy of NotificationBannerViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$NotificationBannerViewStateCopyWith<_NotificationBannerViewState> get copyWith => __$NotificationBannerViewStateCopyWithImpl<_NotificationBannerViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _NotificationBannerViewState&&(identical(other.current, current) || other.current == current)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,current,actions);

@override
String toString() {
  return 'NotificationBannerViewState(current: $current, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$NotificationBannerViewStateCopyWith<$Res> implements $NotificationBannerViewStateCopyWith<$Res> {
  factory _$NotificationBannerViewStateCopyWith(_NotificationBannerViewState value, $Res Function(_NotificationBannerViewState) _then) = __$NotificationBannerViewStateCopyWithImpl;
@override @useResult
$Res call({
 api.InboxItem? current, NotificationBannerViewActions actions
});




}
/// @nodoc
class __$NotificationBannerViewStateCopyWithImpl<$Res>
    implements _$NotificationBannerViewStateCopyWith<$Res> {
  __$NotificationBannerViewStateCopyWithImpl(this._self, this._then);

  final _NotificationBannerViewState _self;
  final $Res Function(_NotificationBannerViewState) _then;

/// Create a copy of NotificationBannerViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? current = freezed,Object? actions = null,}) {
  return _then(_NotificationBannerViewState(
current: freezed == current ? _self.current : current // ignore: cast_nullable_to_non_nullable
as api.InboxItem?,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as NotificationBannerViewActions,
  ));
}


}

// dart format on
