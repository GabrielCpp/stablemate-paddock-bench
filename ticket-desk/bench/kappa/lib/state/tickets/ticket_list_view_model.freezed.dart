// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'ticket_list_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$TicketListViewState {

 List<TicketSummary> get tickets; bool get newestFirst; TicketListViewActions get actions;
/// Create a copy of TicketListViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$TicketListViewStateCopyWith<TicketListViewState> get copyWith => _$TicketListViewStateCopyWithImpl<TicketListViewState>(this as TicketListViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is TicketListViewState&&const DeepCollectionEquality().equals(other.tickets, tickets)&&(identical(other.newestFirst, newestFirst) || other.newestFirst == newestFirst)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,const DeepCollectionEquality().hash(tickets),newestFirst,actions);

@override
String toString() {
  return 'TicketListViewState(tickets: $tickets, newestFirst: $newestFirst, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $TicketListViewStateCopyWith<$Res>  {
  factory $TicketListViewStateCopyWith(TicketListViewState value, $Res Function(TicketListViewState) _then) = _$TicketListViewStateCopyWithImpl;
@useResult
$Res call({
 List<TicketSummary> tickets, bool newestFirst, TicketListViewActions actions
});




}
/// @nodoc
class _$TicketListViewStateCopyWithImpl<$Res>
    implements $TicketListViewStateCopyWith<$Res> {
  _$TicketListViewStateCopyWithImpl(this._self, this._then);

  final TicketListViewState _self;
  final $Res Function(TicketListViewState) _then;

/// Create a copy of TicketListViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? tickets = null,Object? newestFirst = null,Object? actions = null,}) {
  return _then(_self.copyWith(
tickets: null == tickets ? _self.tickets : tickets // ignore: cast_nullable_to_non_nullable
as List<TicketSummary>,newestFirst: null == newestFirst ? _self.newestFirst : newestFirst // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as TicketListViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [TicketListViewState].
extension TicketListViewStatePatterns on TicketListViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _TicketListViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _TicketListViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _TicketListViewState value)  $default,){
final _that = this;
switch (_that) {
case _TicketListViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _TicketListViewState value)?  $default,){
final _that = this;
switch (_that) {
case _TicketListViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( List<TicketSummary> tickets,  bool newestFirst,  TicketListViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _TicketListViewState() when $default != null:
return $default(_that.tickets,_that.newestFirst,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( List<TicketSummary> tickets,  bool newestFirst,  TicketListViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _TicketListViewState():
return $default(_that.tickets,_that.newestFirst,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( List<TicketSummary> tickets,  bool newestFirst,  TicketListViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _TicketListViewState() when $default != null:
return $default(_that.tickets,_that.newestFirst,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _TicketListViewState implements TicketListViewState {
  const _TicketListViewState({final  List<TicketSummary> tickets = const [], this.newestFirst = true, required this.actions}): _tickets = tickets;
  

 final  List<TicketSummary> _tickets;
@override@JsonKey() List<TicketSummary> get tickets {
  if (_tickets is EqualUnmodifiableListView) return _tickets;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_tickets);
}

@override@JsonKey() final  bool newestFirst;
@override final  TicketListViewActions actions;

/// Create a copy of TicketListViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$TicketListViewStateCopyWith<_TicketListViewState> get copyWith => __$TicketListViewStateCopyWithImpl<_TicketListViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _TicketListViewState&&const DeepCollectionEquality().equals(other._tickets, _tickets)&&(identical(other.newestFirst, newestFirst) || other.newestFirst == newestFirst)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,const DeepCollectionEquality().hash(_tickets),newestFirst,actions);

@override
String toString() {
  return 'TicketListViewState(tickets: $tickets, newestFirst: $newestFirst, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$TicketListViewStateCopyWith<$Res> implements $TicketListViewStateCopyWith<$Res> {
  factory _$TicketListViewStateCopyWith(_TicketListViewState value, $Res Function(_TicketListViewState) _then) = __$TicketListViewStateCopyWithImpl;
@override @useResult
$Res call({
 List<TicketSummary> tickets, bool newestFirst, TicketListViewActions actions
});




}
/// @nodoc
class __$TicketListViewStateCopyWithImpl<$Res>
    implements _$TicketListViewStateCopyWith<$Res> {
  __$TicketListViewStateCopyWithImpl(this._self, this._then);

  final _TicketListViewState _self;
  final $Res Function(_TicketListViewState) _then;

/// Create a copy of TicketListViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? tickets = null,Object? newestFirst = null,Object? actions = null,}) {
  return _then(_TicketListViewState(
tickets: null == tickets ? _self._tickets : tickets // ignore: cast_nullable_to_non_nullable
as List<TicketSummary>,newestFirst: null == newestFirst ? _self.newestFirst : newestFirst // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as TicketListViewActions,
  ));
}


}

// dart format on
