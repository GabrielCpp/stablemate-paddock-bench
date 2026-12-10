// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'devices_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$DevicesViewState {

 List<AssetCard> get devices; DevicesViewActions get actions;
/// Create a copy of DevicesViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$DevicesViewStateCopyWith<DevicesViewState> get copyWith => _$DevicesViewStateCopyWithImpl<DevicesViewState>(this as DevicesViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is DevicesViewState&&const DeepCollectionEquality().equals(other.devices, devices)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,const DeepCollectionEquality().hash(devices),actions);

@override
String toString() {
  return 'DevicesViewState(devices: $devices, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $DevicesViewStateCopyWith<$Res>  {
  factory $DevicesViewStateCopyWith(DevicesViewState value, $Res Function(DevicesViewState) _then) = _$DevicesViewStateCopyWithImpl;
@useResult
$Res call({
 List<AssetCard> devices, DevicesViewActions actions
});




}
/// @nodoc
class _$DevicesViewStateCopyWithImpl<$Res>
    implements $DevicesViewStateCopyWith<$Res> {
  _$DevicesViewStateCopyWithImpl(this._self, this._then);

  final DevicesViewState _self;
  final $Res Function(DevicesViewState) _then;

/// Create a copy of DevicesViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? devices = null,Object? actions = null,}) {
  return _then(_self.copyWith(
devices: null == devices ? _self.devices : devices // ignore: cast_nullable_to_non_nullable
as List<AssetCard>,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as DevicesViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [DevicesViewState].
extension DevicesViewStatePatterns on DevicesViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _DevicesViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _DevicesViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _DevicesViewState value)  $default,){
final _that = this;
switch (_that) {
case _DevicesViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _DevicesViewState value)?  $default,){
final _that = this;
switch (_that) {
case _DevicesViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( List<AssetCard> devices,  DevicesViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _DevicesViewState() when $default != null:
return $default(_that.devices,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( List<AssetCard> devices,  DevicesViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _DevicesViewState():
return $default(_that.devices,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( List<AssetCard> devices,  DevicesViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _DevicesViewState() when $default != null:
return $default(_that.devices,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _DevicesViewState implements DevicesViewState {
  const _DevicesViewState({final  List<AssetCard> devices = const [], required this.actions}): _devices = devices;
  

 final  List<AssetCard> _devices;
@override@JsonKey() List<AssetCard> get devices {
  if (_devices is EqualUnmodifiableListView) return _devices;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_devices);
}

@override final  DevicesViewActions actions;

/// Create a copy of DevicesViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$DevicesViewStateCopyWith<_DevicesViewState> get copyWith => __$DevicesViewStateCopyWithImpl<_DevicesViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _DevicesViewState&&const DeepCollectionEquality().equals(other._devices, _devices)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,const DeepCollectionEquality().hash(_devices),actions);

@override
String toString() {
  return 'DevicesViewState(devices: $devices, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$DevicesViewStateCopyWith<$Res> implements $DevicesViewStateCopyWith<$Res> {
  factory _$DevicesViewStateCopyWith(_DevicesViewState value, $Res Function(_DevicesViewState) _then) = __$DevicesViewStateCopyWithImpl;
@override @useResult
$Res call({
 List<AssetCard> devices, DevicesViewActions actions
});




}
/// @nodoc
class __$DevicesViewStateCopyWithImpl<$Res>
    implements _$DevicesViewStateCopyWith<$Res> {
  __$DevicesViewStateCopyWithImpl(this._self, this._then);

  final _DevicesViewState _self;
  final $Res Function(_DevicesViewState) _then;

/// Create a copy of DevicesViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? devices = null,Object? actions = null,}) {
  return _then(_DevicesViewState(
devices: null == devices ? _self._devices : devices // ignore: cast_nullable_to_non_nullable
as List<AssetCard>,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as DevicesViewActions,
  ));
}


}

// dart format on
