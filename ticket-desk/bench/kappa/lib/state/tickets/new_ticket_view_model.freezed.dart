// GENERATED CODE - DO NOT MODIFY BY HAND
// coverage:ignore-file
// ignore_for_file: type=lint
// ignore_for_file: unused_element, deprecated_member_use, deprecated_member_use_from_same_package, use_function_type_syntax_for_parameters, unnecessary_const, avoid_init_to_null, invalid_override_different_default_values_named, prefer_expression_function_bodies, annotate_overrides, invalid_annotation_target, unnecessary_question_mark

part of 'new_ticket_view_model.dart';

// **************************************************************************
// FreezedGenerator
// **************************************************************************

// dart format off
T _$identity<T>(T value) => value;
/// @nodoc
mixin _$AttachmentDraft {

 String get key; String get name; String get id; UploadStatus get status;
/// Create a copy of AttachmentDraft
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$AttachmentDraftCopyWith<AttachmentDraft> get copyWith => _$AttachmentDraftCopyWithImpl<AttachmentDraft>(this as AttachmentDraft, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is AttachmentDraft&&(identical(other.key, key) || other.key == key)&&(identical(other.name, name) || other.name == name)&&(identical(other.id, id) || other.id == id)&&(identical(other.status, status) || other.status == status));
}


@override
int get hashCode => Object.hash(runtimeType,key,name,id,status);

@override
String toString() {
  return 'AttachmentDraft(key: $key, name: $name, id: $id, status: $status)';
}


}

/// @nodoc
abstract mixin class $AttachmentDraftCopyWith<$Res>  {
  factory $AttachmentDraftCopyWith(AttachmentDraft value, $Res Function(AttachmentDraft) _then) = _$AttachmentDraftCopyWithImpl;
@useResult
$Res call({
 String key, String name, String id, UploadStatus status
});




}
/// @nodoc
class _$AttachmentDraftCopyWithImpl<$Res>
    implements $AttachmentDraftCopyWith<$Res> {
  _$AttachmentDraftCopyWithImpl(this._self, this._then);

  final AttachmentDraft _self;
  final $Res Function(AttachmentDraft) _then;

/// Create a copy of AttachmentDraft
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? key = null,Object? name = null,Object? id = null,Object? status = null,}) {
  return _then(_self.copyWith(
key: null == key ? _self.key : key // ignore: cast_nullable_to_non_nullable
as String,name: null == name ? _self.name : name // ignore: cast_nullable_to_non_nullable
as String,id: null == id ? _self.id : id // ignore: cast_nullable_to_non_nullable
as String,status: null == status ? _self.status : status // ignore: cast_nullable_to_non_nullable
as UploadStatus,
  ));
}

}


/// Adds pattern-matching-related methods to [AttachmentDraft].
extension AttachmentDraftPatterns on AttachmentDraft {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _AttachmentDraft value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _AttachmentDraft() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _AttachmentDraft value)  $default,){
final _that = this;
switch (_that) {
case _AttachmentDraft():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _AttachmentDraft value)?  $default,){
final _that = this;
switch (_that) {
case _AttachmentDraft() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String key,  String name,  String id,  UploadStatus status)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _AttachmentDraft() when $default != null:
return $default(_that.key,_that.name,_that.id,_that.status);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String key,  String name,  String id,  UploadStatus status)  $default,) {final _that = this;
switch (_that) {
case _AttachmentDraft():
return $default(_that.key,_that.name,_that.id,_that.status);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String key,  String name,  String id,  UploadStatus status)?  $default,) {final _that = this;
switch (_that) {
case _AttachmentDraft() when $default != null:
return $default(_that.key,_that.name,_that.id,_that.status);case _:
  return null;

}
}

}

/// @nodoc


class _AttachmentDraft implements AttachmentDraft {
  const _AttachmentDraft({required this.key, required this.name, this.id = '', this.status = UploadStatus.uploading});
  

@override final  String key;
@override final  String name;
@override@JsonKey() final  String id;
@override@JsonKey() final  UploadStatus status;

/// Create a copy of AttachmentDraft
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$AttachmentDraftCopyWith<_AttachmentDraft> get copyWith => __$AttachmentDraftCopyWithImpl<_AttachmentDraft>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _AttachmentDraft&&(identical(other.key, key) || other.key == key)&&(identical(other.name, name) || other.name == name)&&(identical(other.id, id) || other.id == id)&&(identical(other.status, status) || other.status == status));
}


@override
int get hashCode => Object.hash(runtimeType,key,name,id,status);

@override
String toString() {
  return 'AttachmentDraft(key: $key, name: $name, id: $id, status: $status)';
}


}

/// @nodoc
abstract mixin class _$AttachmentDraftCopyWith<$Res> implements $AttachmentDraftCopyWith<$Res> {
  factory _$AttachmentDraftCopyWith(_AttachmentDraft value, $Res Function(_AttachmentDraft) _then) = __$AttachmentDraftCopyWithImpl;
@override @useResult
$Res call({
 String key, String name, String id, UploadStatus status
});




}
/// @nodoc
class __$AttachmentDraftCopyWithImpl<$Res>
    implements _$AttachmentDraftCopyWith<$Res> {
  __$AttachmentDraftCopyWithImpl(this._self, this._then);

  final _AttachmentDraft _self;
  final $Res Function(_AttachmentDraft) _then;

/// Create a copy of AttachmentDraft
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? key = null,Object? name = null,Object? id = null,Object? status = null,}) {
  return _then(_AttachmentDraft(
key: null == key ? _self.key : key // ignore: cast_nullable_to_non_nullable
as String,name: null == name ? _self.name : name // ignore: cast_nullable_to_non_nullable
as String,id: null == id ? _self.id : id // ignore: cast_nullable_to_non_nullable
as String,status: null == status ? _self.status : status // ignore: cast_nullable_to_non_nullable
as UploadStatus,
  ));
}


}

/// @nodoc
mixin _$NewTicketViewState {

 String get title; String get description; String get category; String get priority; String get assetId; List<AssetCard> get devices; List<ArticleSummary> get suggestions; List<AttachmentDraft> get attachments; Map<NewTicketField, NewTicketIssue> get issues; bool get hasChanges; bool get isSubmitting; NewTicketViewActions get actions;
/// Create a copy of NewTicketViewState
/// with the given fields replaced by the non-null parameter values.
@JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
$NewTicketViewStateCopyWith<NewTicketViewState> get copyWith => _$NewTicketViewStateCopyWithImpl<NewTicketViewState>(this as NewTicketViewState, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is NewTicketViewState&&(identical(other.title, title) || other.title == title)&&(identical(other.description, description) || other.description == description)&&(identical(other.category, category) || other.category == category)&&(identical(other.priority, priority) || other.priority == priority)&&(identical(other.assetId, assetId) || other.assetId == assetId)&&const DeepCollectionEquality().equals(other.devices, devices)&&const DeepCollectionEquality().equals(other.suggestions, suggestions)&&const DeepCollectionEquality().equals(other.attachments, attachments)&&const DeepCollectionEquality().equals(other.issues, issues)&&(identical(other.hasChanges, hasChanges) || other.hasChanges == hasChanges)&&(identical(other.isSubmitting, isSubmitting) || other.isSubmitting == isSubmitting)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,title,description,category,priority,assetId,const DeepCollectionEquality().hash(devices),const DeepCollectionEquality().hash(suggestions),const DeepCollectionEquality().hash(attachments),const DeepCollectionEquality().hash(issues),hasChanges,isSubmitting,actions);

@override
String toString() {
  return 'NewTicketViewState(title: $title, description: $description, category: $category, priority: $priority, assetId: $assetId, devices: $devices, suggestions: $suggestions, attachments: $attachments, issues: $issues, hasChanges: $hasChanges, isSubmitting: $isSubmitting, actions: $actions)';
}


}

/// @nodoc
abstract mixin class $NewTicketViewStateCopyWith<$Res>  {
  factory $NewTicketViewStateCopyWith(NewTicketViewState value, $Res Function(NewTicketViewState) _then) = _$NewTicketViewStateCopyWithImpl;
@useResult
$Res call({
 String title, String description, String category, String priority, String assetId, List<AssetCard> devices, List<ArticleSummary> suggestions, List<AttachmentDraft> attachments, Map<NewTicketField, NewTicketIssue> issues, bool hasChanges, bool isSubmitting, NewTicketViewActions actions
});




}
/// @nodoc
class _$NewTicketViewStateCopyWithImpl<$Res>
    implements $NewTicketViewStateCopyWith<$Res> {
  _$NewTicketViewStateCopyWithImpl(this._self, this._then);

  final NewTicketViewState _self;
  final $Res Function(NewTicketViewState) _then;

/// Create a copy of NewTicketViewState
/// with the given fields replaced by the non-null parameter values.
@pragma('vm:prefer-inline') @override $Res call({Object? title = null,Object? description = null,Object? category = null,Object? priority = null,Object? assetId = null,Object? devices = null,Object? suggestions = null,Object? attachments = null,Object? issues = null,Object? hasChanges = null,Object? isSubmitting = null,Object? actions = null,}) {
  return _then(_self.copyWith(
title: null == title ? _self.title : title // ignore: cast_nullable_to_non_nullable
as String,description: null == description ? _self.description : description // ignore: cast_nullable_to_non_nullable
as String,category: null == category ? _self.category : category // ignore: cast_nullable_to_non_nullable
as String,priority: null == priority ? _self.priority : priority // ignore: cast_nullable_to_non_nullable
as String,assetId: null == assetId ? _self.assetId : assetId // ignore: cast_nullable_to_non_nullable
as String,devices: null == devices ? _self.devices : devices // ignore: cast_nullable_to_non_nullable
as List<AssetCard>,suggestions: null == suggestions ? _self.suggestions : suggestions // ignore: cast_nullable_to_non_nullable
as List<ArticleSummary>,attachments: null == attachments ? _self.attachments : attachments // ignore: cast_nullable_to_non_nullable
as List<AttachmentDraft>,issues: null == issues ? _self.issues : issues // ignore: cast_nullable_to_non_nullable
as Map<NewTicketField, NewTicketIssue>,hasChanges: null == hasChanges ? _self.hasChanges : hasChanges // ignore: cast_nullable_to_non_nullable
as bool,isSubmitting: null == isSubmitting ? _self.isSubmitting : isSubmitting // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as NewTicketViewActions,
  ));
}

}


/// Adds pattern-matching-related methods to [NewTicketViewState].
extension NewTicketViewStatePatterns on NewTicketViewState {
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

@optionalTypeArgs TResult maybeMap<TResult extends Object?>(TResult Function( _NewTicketViewState value)?  $default,{required TResult orElse(),}){
final _that = this;
switch (_that) {
case _NewTicketViewState() when $default != null:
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

@optionalTypeArgs TResult map<TResult extends Object?>(TResult Function( _NewTicketViewState value)  $default,){
final _that = this;
switch (_that) {
case _NewTicketViewState():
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

@optionalTypeArgs TResult? mapOrNull<TResult extends Object?>(TResult? Function( _NewTicketViewState value)?  $default,){
final _that = this;
switch (_that) {
case _NewTicketViewState() when $default != null:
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

@optionalTypeArgs TResult maybeWhen<TResult extends Object?>(TResult Function( String title,  String description,  String category,  String priority,  String assetId,  List<AssetCard> devices,  List<ArticleSummary> suggestions,  List<AttachmentDraft> attachments,  Map<NewTicketField, NewTicketIssue> issues,  bool hasChanges,  bool isSubmitting,  NewTicketViewActions actions)?  $default,{required TResult orElse(),}) {final _that = this;
switch (_that) {
case _NewTicketViewState() when $default != null:
return $default(_that.title,_that.description,_that.category,_that.priority,_that.assetId,_that.devices,_that.suggestions,_that.attachments,_that.issues,_that.hasChanges,_that.isSubmitting,_that.actions);case _:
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

@optionalTypeArgs TResult when<TResult extends Object?>(TResult Function( String title,  String description,  String category,  String priority,  String assetId,  List<AssetCard> devices,  List<ArticleSummary> suggestions,  List<AttachmentDraft> attachments,  Map<NewTicketField, NewTicketIssue> issues,  bool hasChanges,  bool isSubmitting,  NewTicketViewActions actions)  $default,) {final _that = this;
switch (_that) {
case _NewTicketViewState():
return $default(_that.title,_that.description,_that.category,_that.priority,_that.assetId,_that.devices,_that.suggestions,_that.attachments,_that.issues,_that.hasChanges,_that.isSubmitting,_that.actions);case _:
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

@optionalTypeArgs TResult? whenOrNull<TResult extends Object?>(TResult? Function( String title,  String description,  String category,  String priority,  String assetId,  List<AssetCard> devices,  List<ArticleSummary> suggestions,  List<AttachmentDraft> attachments,  Map<NewTicketField, NewTicketIssue> issues,  bool hasChanges,  bool isSubmitting,  NewTicketViewActions actions)?  $default,) {final _that = this;
switch (_that) {
case _NewTicketViewState() when $default != null:
return $default(_that.title,_that.description,_that.category,_that.priority,_that.assetId,_that.devices,_that.suggestions,_that.attachments,_that.issues,_that.hasChanges,_that.isSubmitting,_that.actions);case _:
  return null;

}
}

}

/// @nodoc


class _NewTicketViewState extends NewTicketViewState {
  const _NewTicketViewState({this.title = '', this.description = '', this.category = 'software', this.priority = 'normal', this.assetId = '', final  List<AssetCard> devices = const [], final  List<ArticleSummary> suggestions = const [], final  List<AttachmentDraft> attachments = const [], final  Map<NewTicketField, NewTicketIssue> issues = const {}, this.hasChanges = false, this.isSubmitting = false, required this.actions}): _devices = devices,_suggestions = suggestions,_attachments = attachments,_issues = issues,super._();
  

@override@JsonKey() final  String title;
@override@JsonKey() final  String description;
@override@JsonKey() final  String category;
@override@JsonKey() final  String priority;
@override@JsonKey() final  String assetId;
 final  List<AssetCard> _devices;
@override@JsonKey() List<AssetCard> get devices {
  if (_devices is EqualUnmodifiableListView) return _devices;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_devices);
}

 final  List<ArticleSummary> _suggestions;
@override@JsonKey() List<ArticleSummary> get suggestions {
  if (_suggestions is EqualUnmodifiableListView) return _suggestions;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_suggestions);
}

 final  List<AttachmentDraft> _attachments;
@override@JsonKey() List<AttachmentDraft> get attachments {
  if (_attachments is EqualUnmodifiableListView) return _attachments;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableListView(_attachments);
}

 final  Map<NewTicketField, NewTicketIssue> _issues;
@override@JsonKey() Map<NewTicketField, NewTicketIssue> get issues {
  if (_issues is EqualUnmodifiableMapView) return _issues;
  // ignore: implicit_dynamic_type
  return EqualUnmodifiableMapView(_issues);
}

@override@JsonKey() final  bool hasChanges;
@override@JsonKey() final  bool isSubmitting;
@override final  NewTicketViewActions actions;

/// Create a copy of NewTicketViewState
/// with the given fields replaced by the non-null parameter values.
@override @JsonKey(includeFromJson: false, includeToJson: false)
@pragma('vm:prefer-inline')
_$NewTicketViewStateCopyWith<_NewTicketViewState> get copyWith => __$NewTicketViewStateCopyWithImpl<_NewTicketViewState>(this, _$identity);



@override
bool operator ==(Object other) {
  return identical(this, other) || (other.runtimeType == runtimeType&&other is _NewTicketViewState&&(identical(other.title, title) || other.title == title)&&(identical(other.description, description) || other.description == description)&&(identical(other.category, category) || other.category == category)&&(identical(other.priority, priority) || other.priority == priority)&&(identical(other.assetId, assetId) || other.assetId == assetId)&&const DeepCollectionEquality().equals(other._devices, _devices)&&const DeepCollectionEquality().equals(other._suggestions, _suggestions)&&const DeepCollectionEquality().equals(other._attachments, _attachments)&&const DeepCollectionEquality().equals(other._issues, _issues)&&(identical(other.hasChanges, hasChanges) || other.hasChanges == hasChanges)&&(identical(other.isSubmitting, isSubmitting) || other.isSubmitting == isSubmitting)&&(identical(other.actions, actions) || other.actions == actions));
}


@override
int get hashCode => Object.hash(runtimeType,title,description,category,priority,assetId,const DeepCollectionEquality().hash(_devices),const DeepCollectionEquality().hash(_suggestions),const DeepCollectionEquality().hash(_attachments),const DeepCollectionEquality().hash(_issues),hasChanges,isSubmitting,actions);

@override
String toString() {
  return 'NewTicketViewState(title: $title, description: $description, category: $category, priority: $priority, assetId: $assetId, devices: $devices, suggestions: $suggestions, attachments: $attachments, issues: $issues, hasChanges: $hasChanges, isSubmitting: $isSubmitting, actions: $actions)';
}


}

/// @nodoc
abstract mixin class _$NewTicketViewStateCopyWith<$Res> implements $NewTicketViewStateCopyWith<$Res> {
  factory _$NewTicketViewStateCopyWith(_NewTicketViewState value, $Res Function(_NewTicketViewState) _then) = __$NewTicketViewStateCopyWithImpl;
@override @useResult
$Res call({
 String title, String description, String category, String priority, String assetId, List<AssetCard> devices, List<ArticleSummary> suggestions, List<AttachmentDraft> attachments, Map<NewTicketField, NewTicketIssue> issues, bool hasChanges, bool isSubmitting, NewTicketViewActions actions
});




}
/// @nodoc
class __$NewTicketViewStateCopyWithImpl<$Res>
    implements _$NewTicketViewStateCopyWith<$Res> {
  __$NewTicketViewStateCopyWithImpl(this._self, this._then);

  final _NewTicketViewState _self;
  final $Res Function(_NewTicketViewState) _then;

/// Create a copy of NewTicketViewState
/// with the given fields replaced by the non-null parameter values.
@override @pragma('vm:prefer-inline') $Res call({Object? title = null,Object? description = null,Object? category = null,Object? priority = null,Object? assetId = null,Object? devices = null,Object? suggestions = null,Object? attachments = null,Object? issues = null,Object? hasChanges = null,Object? isSubmitting = null,Object? actions = null,}) {
  return _then(_NewTicketViewState(
title: null == title ? _self.title : title // ignore: cast_nullable_to_non_nullable
as String,description: null == description ? _self.description : description // ignore: cast_nullable_to_non_nullable
as String,category: null == category ? _self.category : category // ignore: cast_nullable_to_non_nullable
as String,priority: null == priority ? _self.priority : priority // ignore: cast_nullable_to_non_nullable
as String,assetId: null == assetId ? _self.assetId : assetId // ignore: cast_nullable_to_non_nullable
as String,devices: null == devices ? _self._devices : devices // ignore: cast_nullable_to_non_nullable
as List<AssetCard>,suggestions: null == suggestions ? _self._suggestions : suggestions // ignore: cast_nullable_to_non_nullable
as List<ArticleSummary>,attachments: null == attachments ? _self._attachments : attachments // ignore: cast_nullable_to_non_nullable
as List<AttachmentDraft>,issues: null == issues ? _self._issues : issues // ignore: cast_nullable_to_non_nullable
as Map<NewTicketField, NewTicketIssue>,hasChanges: null == hasChanges ? _self.hasChanges : hasChanges // ignore: cast_nullable_to_non_nullable
as bool,isSubmitting: null == isSubmitting ? _self.isSubmitting : isSubmitting // ignore: cast_nullable_to_non_nullable
as bool,actions: null == actions ? _self.actions : actions // ignore: cast_nullable_to_non_nullable
as NewTicketViewActions,
  ));
}


}

// dart format on
