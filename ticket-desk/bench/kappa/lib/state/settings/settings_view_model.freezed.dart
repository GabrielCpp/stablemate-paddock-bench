// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'settings_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$SettingsViewState {

 Settings get settings; SettingsViewActions get actions;
/// Create a copy of SettingsViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$SettingsViewStateCopyWith<SettingsViewState> get copyWith => _$SettingsViewStateCopyWithImpl<SettingsViewState>(this as SettingsViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is SettingsViewState&&(identical(other.settings, settings) || other.settings == settings)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,settings,actions);

@override
String toString() {
  return 'SettingsViewState(settings: $settings, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $SettingsViewStateCopyWith<$Res>  {
  factory $SettingsViewStateCopyWith(SettingsViewState value, $Res Function(SettingsViewState) _then) = _$SettingsViewStateCopyWithImpl;
@useResult
$Res call({
 Settings settings, SettingsViewActions actions
});




}
/// @nodoc
class _$SettingsViewStateCopyWithImpl<$Res>
    implements $SettingsViewStateCopyWith<$Res> {
  _$SettingsViewStateCopyWithImpl(this._self, this._then);

  final SettingsViewState _self;
  final $Res Function(SettingsViewState) _then;

/// Create a copy of SettingsViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? settings = null,Object? actions = null,}) {
  return _then(_self.copyWith(
settings: null == settings ? _self.settings : settings // ignore: cast_nullable_to_non_nullable
as Settings,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as SettingsViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [SettingsViewState].
extension SettingsViewStatePatterns on SettingsViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _SettingsViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _SettingsViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _SettingsViewState value)  $default,){
final _that = this;
switch (_that) {
case _SettingsViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _SettingsViewState value)?  $default,){
final _that = this;
switch (_that) {
case _SettingsViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( Settings settings,  SettingsViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _SettingsViewState() when $default != null:
return $default(_that.settings,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( Settings settings,  SettingsViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _SettingsViewState():
return $default(_that.settings,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( Settings settings,  SettingsViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _SettingsViewState() when $default != null:
return $default(_that.settings,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _SettingsViewState implements SettingsViewState {
  const _SettingsViewState({required this.settings, required this.actions});
  

@override final  Settings settings;
@override final  SettingsViewActions actions;

/// Create a copy of SettingsViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$SettingsViewStateCopyWith<_SettingsViewState> get copyWith => __$SettingsViewStateCopyWithImpl<_SettingsViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _SettingsViewState&&(identical(other.settings, settings) || other.settings == settings)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,settings,actions);

@override
String toString() {
  return 'SettingsViewState(settings: $settings, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$SettingsViewStateCopyWith<$Res> implements $SettingsViewStateCopyWith<$Res> {
  factory _$SettingsViewStateCopyWith(_SettingsViewState value, $Res Function(_SettingsViewState) _then) = __$SettingsViewStateCopyWithImpl;
@override @useResult
$Res call({
 Settings settings, SettingsViewActions actions
});




}
/// @nodoc
class __$SettingsViewStateCopyWithImpl<$Res>
    implements _$SettingsViewStateCopyWith<$Res> {
  __$SettingsViewStateCopyWithImpl(this._self, this._then);

  final _SettingsViewState _self;
  final $Res Function(_SettingsViewState) _then;

/// Create a copy of SettingsViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? settings = null,Object? actions = null,}) {
  return _then(_SettingsViewState(
settings: null == settings ? _self.settings : settings // ignore: cast_nullable_to_non_nullable
as Settings,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as SettingsViewActions,
  ));
}


}

// dart format on
