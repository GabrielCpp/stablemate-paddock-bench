// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'inbox_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$InboxViewState {

 List<InboxItem> get items; int get unreadCount; bool get newestFirst; InboxViewActions get actions;
/// Create a copy of InboxViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$InboxViewStateCopyWith<InboxViewState> get copyWith => _$InboxViewStateCopyWithImpl<InboxViewState>(this as InboxViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is InboxViewState&&const DeepCollectionEquality().equals(other.items, items)&&(identical(other.unreadCount, unreadCount) || other.unreadCount == unreadCount)&&(identical(other.newestFirst, newestFirst) || other.newestFirst == newestFirst)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,const DeepCollectionEquality().hash(items),unreadCount,newestFirst,actions);

@override
String toString() {
  return 'InboxViewState(items: $items, unreadCount: $unreadCount, newestFirst: $newestFirst, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $InboxViewStateCopyWith<$Res>  {
  factory $InboxViewStateCopyWith(InboxViewState value, $Res Function(InboxViewState) _then) = _$InboxViewStateCopyWithImpl;
@useResult
$Res call({
 List<InboxItem> items, int unreadCount, bool newestFirst, InboxViewActions actions
});




}
/// @nodoc
class _$InboxViewStateCopyWithImpl<$Res>
    implements $InboxViewStateCopyWith<$Res> {
  _$InboxViewStateCopyWithImpl(this._self, this._then);

  final InboxViewState _self;
  final $Res Function(InboxViewState) _then;

/// Create a copy of InboxViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? items = null,Object? unreadCount = null,Object? newestFirst = null,Object? actions = null,}) {
  return _then(_self.copyWith(
items: null == items ? _self.items : items // ignore: cast_nullable_to_non_nullable
as List<InboxItem>,unreadCount: null == unreadCount ? _self.unreadCount : unreadCount // ignore: cast_nullable_to_non_nullable
as int,newestFirst: null == newestFirst ? _self.newestFirst : newestFirst // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as InboxViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [InboxViewState].
extension InboxViewStatePatterns on InboxViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _InboxViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _InboxViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _InboxViewState value)  $default,){
final _that = this;
switch (_that) {
case _InboxViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _InboxViewState value)?  $default,){
final _that = this;
switch (_that) {
case _InboxViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( List<InboxItem> items,  int unreadCount,  bool newestFirst,  InboxViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _InboxViewState() when $default != null:
return $default(_that.items,_that.unreadCount,_that.newestFirst,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( List<InboxItem> items,  int unreadCount,  bool newestFirst,  InboxViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _InboxViewState():
return $default(_that.items,_that.unreadCount,_that.newestFirst,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( List<InboxItem> items,  int unreadCount,  bool newestFirst,  InboxViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _InboxViewState() when $default != null:
return $default(_that.items,_that.unreadCount,_that.newestFirst,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _InboxViewState implements InboxViewState {
  const _InboxViewState({final  List<InboxItem> items = const [], this.unreadCount = 0, this.newestFirst = true, required this.actions}): _items = items;
  

 final  List<InboxItem> _items;
@override@JsonKey() List<InboxItem> get items {
  if (_items is EqualUnmodifiableListView) return _items;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_items);
}

@override@JsonKey() final  int unreadCount;
@override@JsonKey() final  bool newestFirst;
@override final  InboxViewActions actions;

/// Create a copy of InboxViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$InboxViewStateCopyWith<_InboxViewState> get copyWith => __$InboxViewStateCopyWithImpl<_InboxViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _InboxViewState&&const DeepCollectionEquality().equals(other._items, _items)&&(identical(other.unreadCount, unreadCount) || other.unreadCount == unreadCount)&&(identical(other.newestFirst, newestFirst) || other.newestFirst == newestFirst)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,const DeepCollectionEquality().hash(_items),unreadCount,newestFirst,actions);

@override
String toString() {
  return 'InboxViewState(items: $items, unreadCount: $unreadCount, newestFirst: $newestFirst, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$InboxViewStateCopyWith<$Res> implements $InboxViewStateCopyWith<$Res> {
  factory _$InboxViewStateCopyWith(_InboxViewState value, $Res Function(_InboxViewState) _then) = __$InboxViewStateCopyWithImpl;
@override @useResult
$Res call({
 List<InboxItem> items, int unreadCount, bool newestFirst, InboxViewActions actions
});




}
/// @nodoc
class __$InboxViewStateCopyWithImpl<$Res>
    implements _$InboxViewStateCopyWith<$Res> {
  __$InboxViewStateCopyWithImpl(this._self, this._then);

  final _InboxViewState _self;
  final $Res Function(_InboxViewState) _then;

/// Create a copy of InboxViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? items = null,Object? unreadCount = null,Object? newestFirst = null,Object? actions = null,}) {
  return _then(_InboxViewState(
items: null == items ? _self._items : items // ignore: cast_nullable_to_non_nullable
as List<InboxItem>,unreadCount: null == unreadCount ? _self.unreadCount : unreadCount // ignore: cast_nullable_to_non_nullable
as int,newestFirst: null == newestFirst ? _self.newestFirst : newestFirst // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as InboxViewActions,
  ));
}


}

// dart format on
