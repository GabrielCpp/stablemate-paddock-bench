// This is a generated file - do not edit.
//
// Generated from mobilegateway/v1/mobilegateway.proto.

// @dart = 3.3

// ignore_for_file: annotate_overrides, camel_case_types, comment_references
// ignore_for_file: constant_identifier_names
// ignore_for_file: curly_braces_in_flow_control_structures
// ignore_for_file: deprecated_member_use_from_same_package, library_prefixes
// ignore_for_file: non_constant_identifier_names, prefer_relative_imports

import 'dart:async' as $async;
import 'dart:core' as $core;

import 'package:fixnum/fixnum.dart' as $fixnum;
import 'package:protobuf/protobuf.dart' as $pb;
import 'package:protobuf/well_known_types/google/protobuf/timestamp.pb.dart'
    as $0;

export 'package:protobuf/protobuf.dart' show GeneratedMessageGenericExtensions;

class TicketSummary extends $pb.GeneratedMessage {
  factory TicketSummary({
    $core.String? id,
    $core.String? title,
    $core.String? status,
    $core.String? statusLabel,
    $core.String? priority,
    $core.String? category,
    $0.Timestamp? slaDue,
    $core.bool? slaBreached,
    $0.Timestamp? updatedAt,
  }) {
    final result = TicketSummary._();
    if (id != null) result.id = id;
    if (title != null) result.title = title;
    if (status != null) result.status = status;
    if (statusLabel != null) result.statusLabel = statusLabel;
    if (priority != null) result.priority = priority;
    if (category != null) result.category = category;
    if (slaDue != null) result.slaDue = slaDue;
    if (slaBreached != null) result.slaBreached = slaBreached;
    if (updatedAt != null) result.updatedAt = updatedAt;
    return result;
  }

  TicketSummary._();

  factory TicketSummary.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      TicketSummary()..mergeFromBuffer(data, registry);
  factory TicketSummary.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      TicketSummary()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'TicketSummary',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: TicketSummary.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'title')
    ..aOS(3, _omitFieldNames ? '' : 'status')
    ..aOS(4, _omitFieldNames ? '' : 'statusLabel')
    ..aOS(5, _omitFieldNames ? '' : 'priority')
    ..aOS(6, _omitFieldNames ? '' : 'category')
    ..aOM<$0.Timestamp>(7, _omitFieldNames ? '' : 'slaDue',
        subBuilder: $0.Timestamp.$_createMessage)
    ..aOB(8, _omitFieldNames ? '' : 'slaBreached')
    ..aOM<$0.Timestamp>(9, _omitFieldNames ? '' : 'updatedAt',
        subBuilder: $0.Timestamp.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  TicketSummary clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  TicketSummary copyWith(void Function(TicketSummary) updates) =>
      super.copyWith((message) => updates(message as TicketSummary))
          as TicketSummary;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use TicketSummary() / TicketSummary.new instead')
  static TicketSummary create() => TicketSummary._();
  static $pb.GeneratedMessage $_createMessage() => TicketSummary._();
  @$core.override
  TicketSummary createEmptyInstance() => TicketSummary._();
  @$core.pragma('dart2js:noInline')
  static TicketSummary getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<TicketSummary>(
          TicketSummary.$_createMessage);
  static TicketSummary? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get title => $_getSZ(1);
  @$pb.TagNumber(2)
  set title($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasTitle() => $_has(1);
  @$pb.TagNumber(2)
  void clearTitle() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get status => $_getSZ(2);
  @$pb.TagNumber(3)
  set status($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasStatus() => $_has(2);
  @$pb.TagNumber(3)
  void clearStatus() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.String get statusLabel => $_getSZ(3);
  @$pb.TagNumber(4)
  set statusLabel($core.String value) => $_setString(3, value);
  @$pb.TagNumber(4)
  $core.bool hasStatusLabel() => $_has(3);
  @$pb.TagNumber(4)
  void clearStatusLabel() => $_clearField(4);

  @$pb.TagNumber(5)
  $core.String get priority => $_getSZ(4);
  @$pb.TagNumber(5)
  set priority($core.String value) => $_setString(4, value);
  @$pb.TagNumber(5)
  $core.bool hasPriority() => $_has(4);
  @$pb.TagNumber(5)
  void clearPriority() => $_clearField(5);

  @$pb.TagNumber(6)
  $core.String get category => $_getSZ(5);
  @$pb.TagNumber(6)
  set category($core.String value) => $_setString(5, value);
  @$pb.TagNumber(6)
  $core.bool hasCategory() => $_has(5);
  @$pb.TagNumber(6)
  void clearCategory() => $_clearField(6);

  @$pb.TagNumber(7)
  $0.Timestamp get slaDue => $_getN(6);
  @$pb.TagNumber(7)
  set slaDue($0.Timestamp value) => $_setField(7, value);
  @$pb.TagNumber(7)
  $core.bool hasSlaDue() => $_has(6);
  @$pb.TagNumber(7)
  void clearSlaDue() => $_clearField(7);
  @$pb.TagNumber(7)
  $0.Timestamp ensureSlaDue() => $_ensure(6);

  @$pb.TagNumber(8)
  $core.bool get slaBreached => $_getBF(7);
  @$pb.TagNumber(8)
  set slaBreached($core.bool value) => $_setBool(7, value);
  @$pb.TagNumber(8)
  $core.bool hasSlaBreached() => $_has(7);
  @$pb.TagNumber(8)
  void clearSlaBreached() => $_clearField(8);

  @$pb.TagNumber(9)
  $0.Timestamp get updatedAt => $_getN(8);
  @$pb.TagNumber(9)
  set updatedAt($0.Timestamp value) => $_setField(9, value);
  @$pb.TagNumber(9)
  $core.bool hasUpdatedAt() => $_has(8);
  @$pb.TagNumber(9)
  void clearUpdatedAt() => $_clearField(9);
  @$pb.TagNumber(9)
  $0.Timestamp ensureUpdatedAt() => $_ensure(8);
}

class ArticleSummary extends $pb.GeneratedMessage {
  factory ArticleSummary({
    $core.String? id,
    $core.String? title,
    $core.String? category,
    $core.int? helpful,
    $0.Timestamp? updatedAt,
  }) {
    final result = ArticleSummary._();
    if (id != null) result.id = id;
    if (title != null) result.title = title;
    if (category != null) result.category = category;
    if (helpful != null) result.helpful = helpful;
    if (updatedAt != null) result.updatedAt = updatedAt;
    return result;
  }

  ArticleSummary._();

  factory ArticleSummary.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ArticleSummary()..mergeFromBuffer(data, registry);
  factory ArticleSummary.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ArticleSummary()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ArticleSummary',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ArticleSummary.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'title')
    ..aOS(3, _omitFieldNames ? '' : 'category')
    ..aI(4, _omitFieldNames ? '' : 'helpful')
    ..aOM<$0.Timestamp>(5, _omitFieldNames ? '' : 'updatedAt',
        subBuilder: $0.Timestamp.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ArticleSummary clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ArticleSummary copyWith(void Function(ArticleSummary) updates) =>
      super.copyWith((message) => updates(message as ArticleSummary))
          as ArticleSummary;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use ArticleSummary() / ArticleSummary.new instead')
  static ArticleSummary create() => ArticleSummary._();
  static $pb.GeneratedMessage $_createMessage() => ArticleSummary._();
  @$core.override
  ArticleSummary createEmptyInstance() => ArticleSummary._();
  @$core.pragma('dart2js:noInline')
  static ArticleSummary getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<ArticleSummary>(
          ArticleSummary.$_createMessage);
  static ArticleSummary? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get title => $_getSZ(1);
  @$pb.TagNumber(2)
  set title($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasTitle() => $_has(1);
  @$pb.TagNumber(2)
  void clearTitle() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get category => $_getSZ(2);
  @$pb.TagNumber(3)
  set category($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasCategory() => $_has(2);
  @$pb.TagNumber(3)
  void clearCategory() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.int get helpful => $_getIZ(3);
  @$pb.TagNumber(4)
  set helpful($core.int value) => $_setSignedInt32(3, value);
  @$pb.TagNumber(4)
  $core.bool hasHelpful() => $_has(3);
  @$pb.TagNumber(4)
  void clearHelpful() => $_clearField(4);

  @$pb.TagNumber(5)
  $0.Timestamp get updatedAt => $_getN(4);
  @$pb.TagNumber(5)
  set updatedAt($0.Timestamp value) => $_setField(5, value);
  @$pb.TagNumber(5)
  $core.bool hasUpdatedAt() => $_has(4);
  @$pb.TagNumber(5)
  void clearUpdatedAt() => $_clearField(5);
  @$pb.TagNumber(5)
  $0.Timestamp ensureUpdatedAt() => $_ensure(4);
}

class Article extends $pb.GeneratedMessage {
  factory Article({
    $core.String? id,
    $core.String? title,
    $core.String? body,
    $core.String? category,
    $core.Iterable<$core.String>? tags,
    $core.int? helpful,
    $core.int? unhelpful,
    $0.Timestamp? updatedAt,
  }) {
    final result = Article._();
    if (id != null) result.id = id;
    if (title != null) result.title = title;
    if (body != null) result.body = body;
    if (category != null) result.category = category;
    if (tags != null) result.tags.addAll(tags);
    if (helpful != null) result.helpful = helpful;
    if (unhelpful != null) result.unhelpful = unhelpful;
    if (updatedAt != null) result.updatedAt = updatedAt;
    return result;
  }

  Article._();

  factory Article.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      Article()..mergeFromBuffer(data, registry);
  factory Article.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      Article()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'Article',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: Article.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'title')
    ..aOS(3, _omitFieldNames ? '' : 'body')
    ..aOS(4, _omitFieldNames ? '' : 'category')
    ..pPS(5, _omitFieldNames ? '' : 'tags')
    ..aI(6, _omitFieldNames ? '' : 'helpful')
    ..aI(7, _omitFieldNames ? '' : 'unhelpful')
    ..aOM<$0.Timestamp>(8, _omitFieldNames ? '' : 'updatedAt',
        subBuilder: $0.Timestamp.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  Article clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  Article copyWith(void Function(Article) updates) =>
      super.copyWith((message) => updates(message as Article)) as Article;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use Article() / Article.new instead')
  static Article create() => Article._();
  static $pb.GeneratedMessage $_createMessage() => Article._();
  @$core.override
  Article createEmptyInstance() => Article._();
  @$core.pragma('dart2js:noInline')
  static Article getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<Article>(Article.$_createMessage);
  static Article? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get title => $_getSZ(1);
  @$pb.TagNumber(2)
  set title($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasTitle() => $_has(1);
  @$pb.TagNumber(2)
  void clearTitle() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get body => $_getSZ(2);
  @$pb.TagNumber(3)
  set body($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasBody() => $_has(2);
  @$pb.TagNumber(3)
  void clearBody() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.String get category => $_getSZ(3);
  @$pb.TagNumber(4)
  set category($core.String value) => $_setString(3, value);
  @$pb.TagNumber(4)
  $core.bool hasCategory() => $_has(3);
  @$pb.TagNumber(4)
  void clearCategory() => $_clearField(4);

  @$pb.TagNumber(5)
  $pb.PbList<$core.String> get tags => $_getList(4);

  @$pb.TagNumber(6)
  $core.int get helpful => $_getIZ(5);
  @$pb.TagNumber(6)
  set helpful($core.int value) => $_setSignedInt32(5, value);
  @$pb.TagNumber(6)
  $core.bool hasHelpful() => $_has(5);
  @$pb.TagNumber(6)
  void clearHelpful() => $_clearField(6);

  @$pb.TagNumber(7)
  $core.int get unhelpful => $_getIZ(6);
  @$pb.TagNumber(7)
  set unhelpful($core.int value) => $_setSignedInt32(6, value);
  @$pb.TagNumber(7)
  $core.bool hasUnhelpful() => $_has(6);
  @$pb.TagNumber(7)
  void clearUnhelpful() => $_clearField(7);

  @$pb.TagNumber(8)
  $0.Timestamp get updatedAt => $_getN(7);
  @$pb.TagNumber(8)
  set updatedAt($0.Timestamp value) => $_setField(8, value);
  @$pb.TagNumber(8)
  $core.bool hasUpdatedAt() => $_has(7);
  @$pb.TagNumber(8)
  void clearUpdatedAt() => $_clearField(8);
  @$pb.TagNumber(8)
  $0.Timestamp ensureUpdatedAt() => $_ensure(7);
}

class AttachmentInfo extends $pb.GeneratedMessage {
  factory AttachmentInfo({
    $core.String? id,
    $core.String? fileName,
    $core.String? contentType,
    $fixnum.Int64? size,
    $core.String? scanStatus,
    $core.bool? downloadable,
  }) {
    final result = AttachmentInfo._();
    if (id != null) result.id = id;
    if (fileName != null) result.fileName = fileName;
    if (contentType != null) result.contentType = contentType;
    if (size != null) result.size = size;
    if (scanStatus != null) result.scanStatus = scanStatus;
    if (downloadable != null) result.downloadable = downloadable;
    return result;
  }

  AttachmentInfo._();

  factory AttachmentInfo.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      AttachmentInfo()..mergeFromBuffer(data, registry);
  factory AttachmentInfo.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      AttachmentInfo()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'AttachmentInfo',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: AttachmentInfo.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'fileName')
    ..aOS(3, _omitFieldNames ? '' : 'contentType')
    ..aInt64(4, _omitFieldNames ? '' : 'size')
    ..aOS(5, _omitFieldNames ? '' : 'scanStatus')
    ..aOB(6, _omitFieldNames ? '' : 'downloadable')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  AttachmentInfo clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  AttachmentInfo copyWith(void Function(AttachmentInfo) updates) =>
      super.copyWith((message) => updates(message as AttachmentInfo))
          as AttachmentInfo;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use AttachmentInfo() / AttachmentInfo.new instead')
  static AttachmentInfo create() => AttachmentInfo._();
  static $pb.GeneratedMessage $_createMessage() => AttachmentInfo._();
  @$core.override
  AttachmentInfo createEmptyInstance() => AttachmentInfo._();
  @$core.pragma('dart2js:noInline')
  static AttachmentInfo getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<AttachmentInfo>(
          AttachmentInfo.$_createMessage);
  static AttachmentInfo? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get fileName => $_getSZ(1);
  @$pb.TagNumber(2)
  set fileName($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasFileName() => $_has(1);
  @$pb.TagNumber(2)
  void clearFileName() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get contentType => $_getSZ(2);
  @$pb.TagNumber(3)
  set contentType($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasContentType() => $_has(2);
  @$pb.TagNumber(3)
  void clearContentType() => $_clearField(3);

  @$pb.TagNumber(4)
  $fixnum.Int64 get size => $_getI64(3);
  @$pb.TagNumber(4)
  set size($fixnum.Int64 value) => $_setInt64(3, value);
  @$pb.TagNumber(4)
  $core.bool hasSize() => $_has(3);
  @$pb.TagNumber(4)
  void clearSize() => $_clearField(4);

  @$pb.TagNumber(5)
  $core.String get scanStatus => $_getSZ(4);
  @$pb.TagNumber(5)
  set scanStatus($core.String value) => $_setString(4, value);
  @$pb.TagNumber(5)
  $core.bool hasScanStatus() => $_has(4);
  @$pb.TagNumber(5)
  void clearScanStatus() => $_clearField(5);

  @$pb.TagNumber(6)
  $core.bool get downloadable => $_getBF(5);
  @$pb.TagNumber(6)
  set downloadable($core.bool value) => $_setBool(5, value);
  @$pb.TagNumber(6)
  $core.bool hasDownloadable() => $_has(5);
  @$pb.TagNumber(6)
  void clearDownloadable() => $_clearField(6);
}

class TicketComment extends $pb.GeneratedMessage {
  factory TicketComment({
    $core.String? id,
    $core.String? authorName,
    $core.String? body,
    $core.bool? mine,
    $core.Iterable<AttachmentInfo>? attachments,
    $0.Timestamp? createdAt,
  }) {
    final result = TicketComment._();
    if (id != null) result.id = id;
    if (authorName != null) result.authorName = authorName;
    if (body != null) result.body = body;
    if (mine != null) result.mine = mine;
    if (attachments != null) result.attachments.addAll(attachments);
    if (createdAt != null) result.createdAt = createdAt;
    return result;
  }

  TicketComment._();

  factory TicketComment.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      TicketComment()..mergeFromBuffer(data, registry);
  factory TicketComment.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      TicketComment()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'TicketComment',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: TicketComment.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'authorName')
    ..aOS(3, _omitFieldNames ? '' : 'body')
    ..aOB(4, _omitFieldNames ? '' : 'mine')
    ..pPM<AttachmentInfo>(5, _omitFieldNames ? '' : 'attachments',
        subBuilder: AttachmentInfo.$_createMessage)
    ..aOM<$0.Timestamp>(6, _omitFieldNames ? '' : 'createdAt',
        subBuilder: $0.Timestamp.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  TicketComment clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  TicketComment copyWith(void Function(TicketComment) updates) =>
      super.copyWith((message) => updates(message as TicketComment))
          as TicketComment;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use TicketComment() / TicketComment.new instead')
  static TicketComment create() => TicketComment._();
  static $pb.GeneratedMessage $_createMessage() => TicketComment._();
  @$core.override
  TicketComment createEmptyInstance() => TicketComment._();
  @$core.pragma('dart2js:noInline')
  static TicketComment getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<TicketComment>(
          TicketComment.$_createMessage);
  static TicketComment? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get authorName => $_getSZ(1);
  @$pb.TagNumber(2)
  set authorName($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasAuthorName() => $_has(1);
  @$pb.TagNumber(2)
  void clearAuthorName() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get body => $_getSZ(2);
  @$pb.TagNumber(3)
  set body($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasBody() => $_has(2);
  @$pb.TagNumber(3)
  void clearBody() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.bool get mine => $_getBF(3);
  @$pb.TagNumber(4)
  set mine($core.bool value) => $_setBool(3, value);
  @$pb.TagNumber(4)
  $core.bool hasMine() => $_has(3);
  @$pb.TagNumber(4)
  void clearMine() => $_clearField(4);

  @$pb.TagNumber(5)
  $pb.PbList<AttachmentInfo> get attachments => $_getList(4);

  @$pb.TagNumber(6)
  $0.Timestamp get createdAt => $_getN(5);
  @$pb.TagNumber(6)
  set createdAt($0.Timestamp value) => $_setField(6, value);
  @$pb.TagNumber(6)
  $core.bool hasCreatedAt() => $_has(5);
  @$pb.TagNumber(6)
  void clearCreatedAt() => $_clearField(6);
  @$pb.TagNumber(6)
  $0.Timestamp ensureCreatedAt() => $_ensure(5);
}

class SlaInfo extends $pb.GeneratedMessage {
  factory SlaInfo({
    $0.Timestamp? responseDue,
    $0.Timestamp? resolutionDue,
    $core.bool? paused,
    $core.bool? responseBreached,
    $core.bool? resolutionBreached,
    $fixnum.Int64? resolutionRemainingMinutes,
  }) {
    final result = SlaInfo._();
    if (responseDue != null) result.responseDue = responseDue;
    if (resolutionDue != null) result.resolutionDue = resolutionDue;
    if (paused != null) result.paused = paused;
    if (responseBreached != null) result.responseBreached = responseBreached;
    if (resolutionBreached != null)
      result.resolutionBreached = resolutionBreached;
    if (resolutionRemainingMinutes != null)
      result.resolutionRemainingMinutes = resolutionRemainingMinutes;
    return result;
  }

  SlaInfo._();

  factory SlaInfo.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SlaInfo()..mergeFromBuffer(data, registry);
  factory SlaInfo.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SlaInfo()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'SlaInfo',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: SlaInfo.$_createMessage)
    ..aOM<$0.Timestamp>(1, _omitFieldNames ? '' : 'responseDue',
        subBuilder: $0.Timestamp.$_createMessage)
    ..aOM<$0.Timestamp>(2, _omitFieldNames ? '' : 'resolutionDue',
        subBuilder: $0.Timestamp.$_createMessage)
    ..aOB(3, _omitFieldNames ? '' : 'paused')
    ..aOB(4, _omitFieldNames ? '' : 'responseBreached')
    ..aOB(5, _omitFieldNames ? '' : 'resolutionBreached')
    ..aInt64(6, _omitFieldNames ? '' : 'resolutionRemainingMinutes')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SlaInfo clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SlaInfo copyWith(void Function(SlaInfo) updates) =>
      super.copyWith((message) => updates(message as SlaInfo)) as SlaInfo;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use SlaInfo() / SlaInfo.new instead')
  static SlaInfo create() => SlaInfo._();
  static $pb.GeneratedMessage $_createMessage() => SlaInfo._();
  @$core.override
  SlaInfo createEmptyInstance() => SlaInfo._();
  @$core.pragma('dart2js:noInline')
  static SlaInfo getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<SlaInfo>(SlaInfo.$_createMessage);
  static SlaInfo? _defaultInstance;

  @$pb.TagNumber(1)
  $0.Timestamp get responseDue => $_getN(0);
  @$pb.TagNumber(1)
  set responseDue($0.Timestamp value) => $_setField(1, value);
  @$pb.TagNumber(1)
  $core.bool hasResponseDue() => $_has(0);
  @$pb.TagNumber(1)
  void clearResponseDue() => $_clearField(1);
  @$pb.TagNumber(1)
  $0.Timestamp ensureResponseDue() => $_ensure(0);

  @$pb.TagNumber(2)
  $0.Timestamp get resolutionDue => $_getN(1);
  @$pb.TagNumber(2)
  set resolutionDue($0.Timestamp value) => $_setField(2, value);
  @$pb.TagNumber(2)
  $core.bool hasResolutionDue() => $_has(1);
  @$pb.TagNumber(2)
  void clearResolutionDue() => $_clearField(2);
  @$pb.TagNumber(2)
  $0.Timestamp ensureResolutionDue() => $_ensure(1);

  @$pb.TagNumber(3)
  $core.bool get paused => $_getBF(2);
  @$pb.TagNumber(3)
  set paused($core.bool value) => $_setBool(2, value);
  @$pb.TagNumber(3)
  $core.bool hasPaused() => $_has(2);
  @$pb.TagNumber(3)
  void clearPaused() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.bool get responseBreached => $_getBF(3);
  @$pb.TagNumber(4)
  set responseBreached($core.bool value) => $_setBool(3, value);
  @$pb.TagNumber(4)
  $core.bool hasResponseBreached() => $_has(3);
  @$pb.TagNumber(4)
  void clearResponseBreached() => $_clearField(4);

  @$pb.TagNumber(5)
  $core.bool get resolutionBreached => $_getBF(4);
  @$pb.TagNumber(5)
  set resolutionBreached($core.bool value) => $_setBool(4, value);
  @$pb.TagNumber(5)
  $core.bool hasResolutionBreached() => $_has(4);
  @$pb.TagNumber(5)
  void clearResolutionBreached() => $_clearField(5);

  @$pb.TagNumber(6)
  $fixnum.Int64 get resolutionRemainingMinutes => $_getI64(5);
  @$pb.TagNumber(6)
  set resolutionRemainingMinutes($fixnum.Int64 value) => $_setInt64(5, value);
  @$pb.TagNumber(6)
  $core.bool hasResolutionRemainingMinutes() => $_has(5);
  @$pb.TagNumber(6)
  void clearResolutionRemainingMinutes() => $_clearField(6);
}

class AssetCard extends $pb.GeneratedMessage {
  factory AssetCard({
    $core.String? id,
    $core.String? tag,
    $core.String? kind,
    $core.String? model,
    $core.String? status,
    $core.String? location,
    $0.Timestamp? warrantyEnd,
  }) {
    final result = AssetCard._();
    if (id != null) result.id = id;
    if (tag != null) result.tag = tag;
    if (kind != null) result.kind = kind;
    if (model != null) result.model = model;
    if (status != null) result.status = status;
    if (location != null) result.location = location;
    if (warrantyEnd != null) result.warrantyEnd = warrantyEnd;
    return result;
  }

  AssetCard._();

  factory AssetCard.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      AssetCard()..mergeFromBuffer(data, registry);
  factory AssetCard.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      AssetCard()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'AssetCard',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: AssetCard.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'tag')
    ..aOS(3, _omitFieldNames ? '' : 'kind')
    ..aOS(4, _omitFieldNames ? '' : 'model')
    ..aOS(5, _omitFieldNames ? '' : 'status')
    ..aOS(6, _omitFieldNames ? '' : 'location')
    ..aOM<$0.Timestamp>(7, _omitFieldNames ? '' : 'warrantyEnd',
        subBuilder: $0.Timestamp.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  AssetCard clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  AssetCard copyWith(void Function(AssetCard) updates) =>
      super.copyWith((message) => updates(message as AssetCard)) as AssetCard;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use AssetCard() / AssetCard.new instead')
  static AssetCard create() => AssetCard._();
  static $pb.GeneratedMessage $_createMessage() => AssetCard._();
  @$core.override
  AssetCard createEmptyInstance() => AssetCard._();
  @$core.pragma('dart2js:noInline')
  static AssetCard getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<AssetCard>(AssetCard.$_createMessage);
  static AssetCard? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get tag => $_getSZ(1);
  @$pb.TagNumber(2)
  set tag($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasTag() => $_has(1);
  @$pb.TagNumber(2)
  void clearTag() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get kind => $_getSZ(2);
  @$pb.TagNumber(3)
  set kind($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasKind() => $_has(2);
  @$pb.TagNumber(3)
  void clearKind() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.String get model => $_getSZ(3);
  @$pb.TagNumber(4)
  set model($core.String value) => $_setString(3, value);
  @$pb.TagNumber(4)
  $core.bool hasModel() => $_has(3);
  @$pb.TagNumber(4)
  void clearModel() => $_clearField(4);

  @$pb.TagNumber(5)
  $core.String get status => $_getSZ(4);
  @$pb.TagNumber(5)
  set status($core.String value) => $_setString(4, value);
  @$pb.TagNumber(5)
  $core.bool hasStatus() => $_has(4);
  @$pb.TagNumber(5)
  void clearStatus() => $_clearField(5);

  @$pb.TagNumber(6)
  $core.String get location => $_getSZ(5);
  @$pb.TagNumber(6)
  set location($core.String value) => $_setString(5, value);
  @$pb.TagNumber(6)
  $core.bool hasLocation() => $_has(5);
  @$pb.TagNumber(6)
  void clearLocation() => $_clearField(6);

  @$pb.TagNumber(7)
  $0.Timestamp get warrantyEnd => $_getN(6);
  @$pb.TagNumber(7)
  set warrantyEnd($0.Timestamp value) => $_setField(7, value);
  @$pb.TagNumber(7)
  $core.bool hasWarrantyEnd() => $_has(6);
  @$pb.TagNumber(7)
  void clearWarrantyEnd() => $_clearField(7);
  @$pb.TagNumber(7)
  $0.Timestamp ensureWarrantyEnd() => $_ensure(6);
}

class InboxItem extends $pb.GeneratedMessage {
  factory InboxItem({
    $core.String? id,
    $core.String? kind,
    $core.String? title,
    $core.String? body,
    $core.String? ticketId,
    $core.String? assetId,
    $core.bool? read,
    $0.Timestamp? createdAt,
  }) {
    final result = InboxItem._();
    if (id != null) result.id = id;
    if (kind != null) result.kind = kind;
    if (title != null) result.title = title;
    if (body != null) result.body = body;
    if (ticketId != null) result.ticketId = ticketId;
    if (assetId != null) result.assetId = assetId;
    if (read != null) result.read = read;
    if (createdAt != null) result.createdAt = createdAt;
    return result;
  }

  InboxItem._();

  factory InboxItem.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      InboxItem()..mergeFromBuffer(data, registry);
  factory InboxItem.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      InboxItem()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'InboxItem',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: InboxItem.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'id')
    ..aOS(2, _omitFieldNames ? '' : 'kind')
    ..aOS(3, _omitFieldNames ? '' : 'title')
    ..aOS(4, _omitFieldNames ? '' : 'body')
    ..aOS(5, _omitFieldNames ? '' : 'ticketId')
    ..aOS(6, _omitFieldNames ? '' : 'assetId')
    ..aOB(7, _omitFieldNames ? '' : 'read')
    ..aOM<$0.Timestamp>(8, _omitFieldNames ? '' : 'createdAt',
        subBuilder: $0.Timestamp.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  InboxItem clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  InboxItem copyWith(void Function(InboxItem) updates) =>
      super.copyWith((message) => updates(message as InboxItem)) as InboxItem;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use InboxItem() / InboxItem.new instead')
  static InboxItem create() => InboxItem._();
  static $pb.GeneratedMessage $_createMessage() => InboxItem._();
  @$core.override
  InboxItem createEmptyInstance() => InboxItem._();
  @$core.pragma('dart2js:noInline')
  static InboxItem getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<InboxItem>(InboxItem.$_createMessage);
  static InboxItem? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get id => $_getSZ(0);
  @$pb.TagNumber(1)
  set id($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasId() => $_has(0);
  @$pb.TagNumber(1)
  void clearId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get kind => $_getSZ(1);
  @$pb.TagNumber(2)
  set kind($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasKind() => $_has(1);
  @$pb.TagNumber(2)
  void clearKind() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get title => $_getSZ(2);
  @$pb.TagNumber(3)
  set title($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasTitle() => $_has(2);
  @$pb.TagNumber(3)
  void clearTitle() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.String get body => $_getSZ(3);
  @$pb.TagNumber(4)
  set body($core.String value) => $_setString(3, value);
  @$pb.TagNumber(4)
  $core.bool hasBody() => $_has(3);
  @$pb.TagNumber(4)
  void clearBody() => $_clearField(4);

  @$pb.TagNumber(5)
  $core.String get ticketId => $_getSZ(4);
  @$pb.TagNumber(5)
  set ticketId($core.String value) => $_setString(4, value);
  @$pb.TagNumber(5)
  $core.bool hasTicketId() => $_has(4);
  @$pb.TagNumber(5)
  void clearTicketId() => $_clearField(5);

  @$pb.TagNumber(6)
  $core.String get assetId => $_getSZ(5);
  @$pb.TagNumber(6)
  set assetId($core.String value) => $_setString(5, value);
  @$pb.TagNumber(6)
  $core.bool hasAssetId() => $_has(5);
  @$pb.TagNumber(6)
  void clearAssetId() => $_clearField(6);

  @$pb.TagNumber(7)
  $core.bool get read => $_getBF(6);
  @$pb.TagNumber(7)
  set read($core.bool value) => $_setBool(6, value);
  @$pb.TagNumber(7)
  $core.bool hasRead() => $_has(6);
  @$pb.TagNumber(7)
  void clearRead() => $_clearField(7);

  @$pb.TagNumber(8)
  $0.Timestamp get createdAt => $_getN(7);
  @$pb.TagNumber(8)
  set createdAt($0.Timestamp value) => $_setField(8, value);
  @$pb.TagNumber(8)
  $core.bool hasCreatedAt() => $_has(7);
  @$pb.TagNumber(8)
  void clearCreatedAt() => $_clearField(8);
  @$pb.TagNumber(8)
  $0.Timestamp ensureCreatedAt() => $_ensure(7);
}

class ChannelPreference extends $pb.GeneratedMessage {
  factory ChannelPreference({
    $core.String? kind,
    $core.bool? push,
    $core.bool? sms,
    $core.bool? inApp,
  }) {
    final result = ChannelPreference._();
    if (kind != null) result.kind = kind;
    if (push != null) result.push = push;
    if (sms != null) result.sms = sms;
    if (inApp != null) result.inApp = inApp;
    return result;
  }

  ChannelPreference._();

  factory ChannelPreference.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ChannelPreference()..mergeFromBuffer(data, registry);
  factory ChannelPreference.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ChannelPreference()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ChannelPreference',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ChannelPreference.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'kind')
    ..aOB(2, _omitFieldNames ? '' : 'push')
    ..aOB(3, _omitFieldNames ? '' : 'sms')
    ..aOB(4, _omitFieldNames ? '' : 'inApp')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ChannelPreference clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ChannelPreference copyWith(void Function(ChannelPreference) updates) =>
      super.copyWith((message) => updates(message as ChannelPreference))
          as ChannelPreference;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use ChannelPreference() / ChannelPreference.new instead')
  static ChannelPreference create() => ChannelPreference._();
  static $pb.GeneratedMessage $_createMessage() => ChannelPreference._();
  @$core.override
  ChannelPreference createEmptyInstance() => ChannelPreference._();
  @$core.pragma('dart2js:noInline')
  static ChannelPreference getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<ChannelPreference>(
          ChannelPreference.$_createMessage);
  static ChannelPreference? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get kind => $_getSZ(0);
  @$pb.TagNumber(1)
  set kind($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasKind() => $_has(0);
  @$pb.TagNumber(1)
  void clearKind() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.bool get push => $_getBF(1);
  @$pb.TagNumber(2)
  set push($core.bool value) => $_setBool(1, value);
  @$pb.TagNumber(2)
  $core.bool hasPush() => $_has(1);
  @$pb.TagNumber(2)
  void clearPush() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.bool get sms => $_getBF(2);
  @$pb.TagNumber(3)
  set sms($core.bool value) => $_setBool(2, value);
  @$pb.TagNumber(3)
  $core.bool hasSms() => $_has(2);
  @$pb.TagNumber(3)
  void clearSms() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.bool get inApp => $_getBF(3);
  @$pb.TagNumber(4)
  set inApp($core.bool value) => $_setBool(3, value);
  @$pb.TagNumber(4)
  $core.bool hasInApp() => $_has(3);
  @$pb.TagNumber(4)
  void clearInApp() => $_clearField(4);
}

class Settings extends $pb.GeneratedMessage {
  factory Settings({
    $core.Iterable<ChannelPreference>? channels,
    $core.String? locale,
    $core.String? timeZone,
  }) {
    final result = Settings._();
    if (channels != null) result.channels.addAll(channels);
    if (locale != null) result.locale = locale;
    if (timeZone != null) result.timeZone = timeZone;
    return result;
  }

  Settings._();

  factory Settings.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      Settings()..mergeFromBuffer(data, registry);
  factory Settings.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      Settings()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'Settings',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: Settings.$_createMessage)
    ..pPM<ChannelPreference>(1, _omitFieldNames ? '' : 'channels',
        subBuilder: ChannelPreference.$_createMessage)
    ..aOS(2, _omitFieldNames ? '' : 'locale')
    ..aOS(3, _omitFieldNames ? '' : 'timeZone')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  Settings clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  Settings copyWith(void Function(Settings) updates) =>
      super.copyWith((message) => updates(message as Settings)) as Settings;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use Settings() / Settings.new instead')
  static Settings create() => Settings._();
  static $pb.GeneratedMessage $_createMessage() => Settings._();
  @$core.override
  Settings createEmptyInstance() => Settings._();
  @$core.pragma('dart2js:noInline')
  static Settings getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<Settings>(Settings.$_createMessage);
  static Settings? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<ChannelPreference> get channels => $_getList(0);

  @$pb.TagNumber(2)
  $core.String get locale => $_getSZ(1);
  @$pb.TagNumber(2)
  set locale($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasLocale() => $_has(1);
  @$pb.TagNumber(2)
  void clearLocale() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get timeZone => $_getSZ(2);
  @$pb.TagNumber(3)
  set timeZone($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasTimeZone() => $_has(2);
  @$pb.TagNumber(3)
  void clearTimeZone() => $_clearField(3);
}

class GetHomeRequest extends $pb.GeneratedMessage {
  factory GetHomeRequest() => GetHomeRequest._();

  GetHomeRequest._();

  factory GetHomeRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetHomeRequest()..mergeFromBuffer(data, registry);
  factory GetHomeRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetHomeRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetHomeRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetHomeRequest.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetHomeRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetHomeRequest copyWith(void Function(GetHomeRequest) updates) =>
      super.copyWith((message) => updates(message as GetHomeRequest))
          as GetHomeRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use GetHomeRequest() / GetHomeRequest.new instead')
  static GetHomeRequest create() => GetHomeRequest._();
  static $pb.GeneratedMessage $_createMessage() => GetHomeRequest._();
  @$core.override
  GetHomeRequest createEmptyInstance() => GetHomeRequest._();
  @$core.pragma('dart2js:noInline')
  static GetHomeRequest getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<GetHomeRequest>(
          GetHomeRequest.$_createMessage);
  static GetHomeRequest? _defaultInstance;
}

class GetHomeResponse extends $pb.GeneratedMessage {
  factory GetHomeResponse({
    $core.String? displayName,
    $core.Iterable<TicketSummary>? openTickets,
    $core.int? unreadCount,
    $core.int? assetCount,
    $core.Iterable<ArticleSummary>? newestArticles,
  }) {
    final result = GetHomeResponse._();
    if (displayName != null) result.displayName = displayName;
    if (openTickets != null) result.openTickets.addAll(openTickets);
    if (unreadCount != null) result.unreadCount = unreadCount;
    if (assetCount != null) result.assetCount = assetCount;
    if (newestArticles != null) result.newestArticles.addAll(newestArticles);
    return result;
  }

  GetHomeResponse._();

  factory GetHomeResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetHomeResponse()..mergeFromBuffer(data, registry);
  factory GetHomeResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetHomeResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetHomeResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetHomeResponse.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'displayName')
    ..pPM<TicketSummary>(2, _omitFieldNames ? '' : 'openTickets',
        subBuilder: TicketSummary.$_createMessage)
    ..aI(3, _omitFieldNames ? '' : 'unreadCount')
    ..aI(4, _omitFieldNames ? '' : 'assetCount')
    ..pPM<ArticleSummary>(5, _omitFieldNames ? '' : 'newestArticles',
        subBuilder: ArticleSummary.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetHomeResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetHomeResponse copyWith(void Function(GetHomeResponse) updates) =>
      super.copyWith((message) => updates(message as GetHomeResponse))
          as GetHomeResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use GetHomeResponse() / GetHomeResponse.new instead')
  static GetHomeResponse create() => GetHomeResponse._();
  static $pb.GeneratedMessage $_createMessage() => GetHomeResponse._();
  @$core.override
  GetHomeResponse createEmptyInstance() => GetHomeResponse._();
  @$core.pragma('dart2js:noInline')
  static GetHomeResponse getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<GetHomeResponse>(
          GetHomeResponse.$_createMessage);
  static GetHomeResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get displayName => $_getSZ(0);
  @$pb.TagNumber(1)
  set displayName($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasDisplayName() => $_has(0);
  @$pb.TagNumber(1)
  void clearDisplayName() => $_clearField(1);

  @$pb.TagNumber(2)
  $pb.PbList<TicketSummary> get openTickets => $_getList(1);

  @$pb.TagNumber(3)
  $core.int get unreadCount => $_getIZ(2);
  @$pb.TagNumber(3)
  set unreadCount($core.int value) => $_setSignedInt32(2, value);
  @$pb.TagNumber(3)
  $core.bool hasUnreadCount() => $_has(2);
  @$pb.TagNumber(3)
  void clearUnreadCount() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.int get assetCount => $_getIZ(3);
  @$pb.TagNumber(4)
  set assetCount($core.int value) => $_setSignedInt32(3, value);
  @$pb.TagNumber(4)
  $core.bool hasAssetCount() => $_has(3);
  @$pb.TagNumber(4)
  void clearAssetCount() => $_clearField(4);

  @$pb.TagNumber(5)
  $pb.PbList<ArticleSummary> get newestArticles => $_getList(4);
}

class ListMyTicketsRequest extends $pb.GeneratedMessage {
  factory ListMyTicketsRequest({
    $core.int? pageSize,
    $core.String? pageToken,
  }) {
    final result = ListMyTicketsRequest._();
    if (pageSize != null) result.pageSize = pageSize;
    if (pageToken != null) result.pageToken = pageToken;
    return result;
  }

  ListMyTicketsRequest._();

  factory ListMyTicketsRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyTicketsRequest()..mergeFromBuffer(data, registry);
  factory ListMyTicketsRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyTicketsRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ListMyTicketsRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ListMyTicketsRequest.$_createMessage)
    ..aI(1, _omitFieldNames ? '' : 'pageSize')
    ..aOS(2, _omitFieldNames ? '' : 'pageToken')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyTicketsRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyTicketsRequest copyWith(void Function(ListMyTicketsRequest) updates) =>
      super.copyWith((message) => updates(message as ListMyTicketsRequest))
          as ListMyTicketsRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use ListMyTicketsRequest() / ListMyTicketsRequest.new instead')
  static ListMyTicketsRequest create() => ListMyTicketsRequest._();
  static $pb.GeneratedMessage $_createMessage() => ListMyTicketsRequest._();
  @$core.override
  ListMyTicketsRequest createEmptyInstance() => ListMyTicketsRequest._();
  @$core.pragma('dart2js:noInline')
  static ListMyTicketsRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ListMyTicketsRequest>(
          ListMyTicketsRequest.$_createMessage);
  static ListMyTicketsRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.int get pageSize => $_getIZ(0);
  @$pb.TagNumber(1)
  set pageSize($core.int value) => $_setSignedInt32(0, value);
  @$pb.TagNumber(1)
  $core.bool hasPageSize() => $_has(0);
  @$pb.TagNumber(1)
  void clearPageSize() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get pageToken => $_getSZ(1);
  @$pb.TagNumber(2)
  set pageToken($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasPageToken() => $_has(1);
  @$pb.TagNumber(2)
  void clearPageToken() => $_clearField(2);
}

class ListMyTicketsResponse extends $pb.GeneratedMessage {
  factory ListMyTicketsResponse({
    $core.Iterable<TicketSummary>? tickets,
    $core.String? nextPageToken,
  }) {
    final result = ListMyTicketsResponse._();
    if (tickets != null) result.tickets.addAll(tickets);
    if (nextPageToken != null) result.nextPageToken = nextPageToken;
    return result;
  }

  ListMyTicketsResponse._();

  factory ListMyTicketsResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyTicketsResponse()..mergeFromBuffer(data, registry);
  factory ListMyTicketsResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyTicketsResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ListMyTicketsResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ListMyTicketsResponse.$_createMessage)
    ..pPM<TicketSummary>(1, _omitFieldNames ? '' : 'tickets',
        subBuilder: TicketSummary.$_createMessage)
    ..aOS(2, _omitFieldNames ? '' : 'nextPageToken')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyTicketsResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyTicketsResponse copyWith(
          void Function(ListMyTicketsResponse) updates) =>
      super.copyWith((message) => updates(message as ListMyTicketsResponse))
          as ListMyTicketsResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use ListMyTicketsResponse() / ListMyTicketsResponse.new instead')
  static ListMyTicketsResponse create() => ListMyTicketsResponse._();
  static $pb.GeneratedMessage $_createMessage() => ListMyTicketsResponse._();
  @$core.override
  ListMyTicketsResponse createEmptyInstance() => ListMyTicketsResponse._();
  @$core.pragma('dart2js:noInline')
  static ListMyTicketsResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ListMyTicketsResponse>(
          ListMyTicketsResponse.$_createMessage);
  static ListMyTicketsResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<TicketSummary> get tickets => $_getList(0);

  @$pb.TagNumber(2)
  $core.String get nextPageToken => $_getSZ(1);
  @$pb.TagNumber(2)
  set nextPageToken($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasNextPageToken() => $_has(1);
  @$pb.TagNumber(2)
  void clearNextPageToken() => $_clearField(2);
}

class GetTicketDetailRequest extends $pb.GeneratedMessage {
  factory GetTicketDetailRequest({
    $core.String? ticketId,
  }) {
    final result = GetTicketDetailRequest._();
    if (ticketId != null) result.ticketId = ticketId;
    return result;
  }

  GetTicketDetailRequest._();

  factory GetTicketDetailRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetTicketDetailRequest()..mergeFromBuffer(data, registry);
  factory GetTicketDetailRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetTicketDetailRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetTicketDetailRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetTicketDetailRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'ticketId')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetTicketDetailRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetTicketDetailRequest copyWith(
          void Function(GetTicketDetailRequest) updates) =>
      super.copyWith((message) => updates(message as GetTicketDetailRequest))
          as GetTicketDetailRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use GetTicketDetailRequest() / GetTicketDetailRequest.new instead')
  static GetTicketDetailRequest create() => GetTicketDetailRequest._();
  static $pb.GeneratedMessage $_createMessage() => GetTicketDetailRequest._();
  @$core.override
  GetTicketDetailRequest createEmptyInstance() => GetTicketDetailRequest._();
  @$core.pragma('dart2js:noInline')
  static GetTicketDetailRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<GetTicketDetailRequest>(
          GetTicketDetailRequest.$_createMessage);
  static GetTicketDetailRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get ticketId => $_getSZ(0);
  @$pb.TagNumber(1)
  set ticketId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasTicketId() => $_has(0);
  @$pb.TagNumber(1)
  void clearTicketId() => $_clearField(1);
}

class GetTicketDetailResponse extends $pb.GeneratedMessage {
  factory GetTicketDetailResponse({
    TicketSummary? ticket,
    $core.String? description,
    $core.String? assigneeName,
    $core.Iterable<TicketComment>? comments,
    $core.Iterable<AttachmentInfo>? attachments,
    SlaInfo? sla,
    $core.Iterable<AssetCard>? assets,
    $core.bool? canComment,
    $core.bool? canReopen,
  }) {
    final result = GetTicketDetailResponse._();
    if (ticket != null) result.ticket = ticket;
    if (description != null) result.description = description;
    if (assigneeName != null) result.assigneeName = assigneeName;
    if (comments != null) result.comments.addAll(comments);
    if (attachments != null) result.attachments.addAll(attachments);
    if (sla != null) result.sla = sla;
    if (assets != null) result.assets.addAll(assets);
    if (canComment != null) result.canComment = canComment;
    if (canReopen != null) result.canReopen = canReopen;
    return result;
  }

  GetTicketDetailResponse._();

  factory GetTicketDetailResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetTicketDetailResponse()..mergeFromBuffer(data, registry);
  factory GetTicketDetailResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetTicketDetailResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetTicketDetailResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetTicketDetailResponse.$_createMessage)
    ..aOM<TicketSummary>(1, _omitFieldNames ? '' : 'ticket',
        subBuilder: TicketSummary.$_createMessage)
    ..aOS(2, _omitFieldNames ? '' : 'description')
    ..aOS(3, _omitFieldNames ? '' : 'assigneeName')
    ..pPM<TicketComment>(4, _omitFieldNames ? '' : 'comments',
        subBuilder: TicketComment.$_createMessage)
    ..pPM<AttachmentInfo>(5, _omitFieldNames ? '' : 'attachments',
        subBuilder: AttachmentInfo.$_createMessage)
    ..aOM<SlaInfo>(6, _omitFieldNames ? '' : 'sla',
        subBuilder: SlaInfo.$_createMessage)
    ..pPM<AssetCard>(7, _omitFieldNames ? '' : 'assets',
        subBuilder: AssetCard.$_createMessage)
    ..aOB(8, _omitFieldNames ? '' : 'canComment')
    ..aOB(9, _omitFieldNames ? '' : 'canReopen')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetTicketDetailResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetTicketDetailResponse copyWith(
          void Function(GetTicketDetailResponse) updates) =>
      super.copyWith((message) => updates(message as GetTicketDetailResponse))
          as GetTicketDetailResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use GetTicketDetailResponse() / GetTicketDetailResponse.new instead')
  static GetTicketDetailResponse create() => GetTicketDetailResponse._();
  static $pb.GeneratedMessage $_createMessage() => GetTicketDetailResponse._();
  @$core.override
  GetTicketDetailResponse createEmptyInstance() => GetTicketDetailResponse._();
  @$core.pragma('dart2js:noInline')
  static GetTicketDetailResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<GetTicketDetailResponse>(
          GetTicketDetailResponse.$_createMessage);
  static GetTicketDetailResponse? _defaultInstance;

  @$pb.TagNumber(1)
  TicketSummary get ticket => $_getN(0);
  @$pb.TagNumber(1)
  set ticket(TicketSummary value) => $_setField(1, value);
  @$pb.TagNumber(1)
  $core.bool hasTicket() => $_has(0);
  @$pb.TagNumber(1)
  void clearTicket() => $_clearField(1);
  @$pb.TagNumber(1)
  TicketSummary ensureTicket() => $_ensure(0);

  @$pb.TagNumber(2)
  $core.String get description => $_getSZ(1);
  @$pb.TagNumber(2)
  set description($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasDescription() => $_has(1);
  @$pb.TagNumber(2)
  void clearDescription() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get assigneeName => $_getSZ(2);
  @$pb.TagNumber(3)
  set assigneeName($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasAssigneeName() => $_has(2);
  @$pb.TagNumber(3)
  void clearAssigneeName() => $_clearField(3);

  @$pb.TagNumber(4)
  $pb.PbList<TicketComment> get comments => $_getList(3);

  @$pb.TagNumber(5)
  $pb.PbList<AttachmentInfo> get attachments => $_getList(4);

  @$pb.TagNumber(6)
  SlaInfo get sla => $_getN(5);
  @$pb.TagNumber(6)
  set sla(SlaInfo value) => $_setField(6, value);
  @$pb.TagNumber(6)
  $core.bool hasSla() => $_has(5);
  @$pb.TagNumber(6)
  void clearSla() => $_clearField(6);
  @$pb.TagNumber(6)
  SlaInfo ensureSla() => $_ensure(5);

  @$pb.TagNumber(7)
  $pb.PbList<AssetCard> get assets => $_getList(6);

  @$pb.TagNumber(8)
  $core.bool get canComment => $_getBF(7);
  @$pb.TagNumber(8)
  set canComment($core.bool value) => $_setBool(7, value);
  @$pb.TagNumber(8)
  $core.bool hasCanComment() => $_has(7);
  @$pb.TagNumber(8)
  void clearCanComment() => $_clearField(8);

  @$pb.TagNumber(9)
  $core.bool get canReopen => $_getBF(8);
  @$pb.TagNumber(9)
  set canReopen($core.bool value) => $_setBool(8, value);
  @$pb.TagNumber(9)
  $core.bool hasCanReopen() => $_has(8);
  @$pb.TagNumber(9)
  void clearCanReopen() => $_clearField(9);
}

class CreateTicketRequest extends $pb.GeneratedMessage {
  factory CreateTicketRequest({
    $core.String? title,
    $core.String? description,
    $core.String? category,
    $core.String? priority,
    $core.Iterable<$core.String>? assetIds,
    $core.Iterable<$core.String>? attachmentIds,
  }) {
    final result = CreateTicketRequest._();
    if (title != null) result.title = title;
    if (description != null) result.description = description;
    if (category != null) result.category = category;
    if (priority != null) result.priority = priority;
    if (assetIds != null) result.assetIds.addAll(assetIds);
    if (attachmentIds != null) result.attachmentIds.addAll(attachmentIds);
    return result;
  }

  CreateTicketRequest._();

  factory CreateTicketRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      CreateTicketRequest()..mergeFromBuffer(data, registry);
  factory CreateTicketRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      CreateTicketRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'CreateTicketRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: CreateTicketRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'title')
    ..aOS(2, _omitFieldNames ? '' : 'description')
    ..aOS(3, _omitFieldNames ? '' : 'category')
    ..aOS(4, _omitFieldNames ? '' : 'priority')
    ..pPS(5, _omitFieldNames ? '' : 'assetIds')
    ..pPS(6, _omitFieldNames ? '' : 'attachmentIds')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  CreateTicketRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  CreateTicketRequest copyWith(void Function(CreateTicketRequest) updates) =>
      super.copyWith((message) => updates(message as CreateTicketRequest))
          as CreateTicketRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core
      .Deprecated('Use CreateTicketRequest() / CreateTicketRequest.new instead')
  static CreateTicketRequest create() => CreateTicketRequest._();
  static $pb.GeneratedMessage $_createMessage() => CreateTicketRequest._();
  @$core.override
  CreateTicketRequest createEmptyInstance() => CreateTicketRequest._();
  @$core.pragma('dart2js:noInline')
  static CreateTicketRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<CreateTicketRequest>(
          CreateTicketRequest.$_createMessage);
  static CreateTicketRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get title => $_getSZ(0);
  @$pb.TagNumber(1)
  set title($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasTitle() => $_has(0);
  @$pb.TagNumber(1)
  void clearTitle() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get description => $_getSZ(1);
  @$pb.TagNumber(2)
  set description($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasDescription() => $_has(1);
  @$pb.TagNumber(2)
  void clearDescription() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get category => $_getSZ(2);
  @$pb.TagNumber(3)
  set category($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasCategory() => $_has(2);
  @$pb.TagNumber(3)
  void clearCategory() => $_clearField(3);

  @$pb.TagNumber(4)
  $core.String get priority => $_getSZ(3);
  @$pb.TagNumber(4)
  set priority($core.String value) => $_setString(3, value);
  @$pb.TagNumber(4)
  $core.bool hasPriority() => $_has(3);
  @$pb.TagNumber(4)
  void clearPriority() => $_clearField(4);

  @$pb.TagNumber(5)
  $pb.PbList<$core.String> get assetIds => $_getList(4);

  @$pb.TagNumber(6)
  $pb.PbList<$core.String> get attachmentIds => $_getList(5);
}

class CreateTicketResponse extends $pb.GeneratedMessage {
  factory CreateTicketResponse({
    TicketSummary? ticket,
    $core.Iterable<ArticleSummary>? suggestions,
  }) {
    final result = CreateTicketResponse._();
    if (ticket != null) result.ticket = ticket;
    if (suggestions != null) result.suggestions.addAll(suggestions);
    return result;
  }

  CreateTicketResponse._();

  factory CreateTicketResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      CreateTicketResponse()..mergeFromBuffer(data, registry);
  factory CreateTicketResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      CreateTicketResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'CreateTicketResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: CreateTicketResponse.$_createMessage)
    ..aOM<TicketSummary>(1, _omitFieldNames ? '' : 'ticket',
        subBuilder: TicketSummary.$_createMessage)
    ..pPM<ArticleSummary>(2, _omitFieldNames ? '' : 'suggestions',
        subBuilder: ArticleSummary.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  CreateTicketResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  CreateTicketResponse copyWith(void Function(CreateTicketResponse) updates) =>
      super.copyWith((message) => updates(message as CreateTicketResponse))
          as CreateTicketResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use CreateTicketResponse() / CreateTicketResponse.new instead')
  static CreateTicketResponse create() => CreateTicketResponse._();
  static $pb.GeneratedMessage $_createMessage() => CreateTicketResponse._();
  @$core.override
  CreateTicketResponse createEmptyInstance() => CreateTicketResponse._();
  @$core.pragma('dart2js:noInline')
  static CreateTicketResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<CreateTicketResponse>(
          CreateTicketResponse.$_createMessage);
  static CreateTicketResponse? _defaultInstance;

  @$pb.TagNumber(1)
  TicketSummary get ticket => $_getN(0);
  @$pb.TagNumber(1)
  set ticket(TicketSummary value) => $_setField(1, value);
  @$pb.TagNumber(1)
  $core.bool hasTicket() => $_has(0);
  @$pb.TagNumber(1)
  void clearTicket() => $_clearField(1);
  @$pb.TagNumber(1)
  TicketSummary ensureTicket() => $_ensure(0);

  @$pb.TagNumber(2)
  $pb.PbList<ArticleSummary> get suggestions => $_getList(1);
}

class SuggestArticlesRequest extends $pb.GeneratedMessage {
  factory SuggestArticlesRequest({
    $core.String? title,
    $core.String? category,
  }) {
    final result = SuggestArticlesRequest._();
    if (title != null) result.title = title;
    if (category != null) result.category = category;
    return result;
  }

  SuggestArticlesRequest._();

  factory SuggestArticlesRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SuggestArticlesRequest()..mergeFromBuffer(data, registry);
  factory SuggestArticlesRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SuggestArticlesRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'SuggestArticlesRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: SuggestArticlesRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'title')
    ..aOS(2, _omitFieldNames ? '' : 'category')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SuggestArticlesRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SuggestArticlesRequest copyWith(
          void Function(SuggestArticlesRequest) updates) =>
      super.copyWith((message) => updates(message as SuggestArticlesRequest))
          as SuggestArticlesRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use SuggestArticlesRequest() / SuggestArticlesRequest.new instead')
  static SuggestArticlesRequest create() => SuggestArticlesRequest._();
  static $pb.GeneratedMessage $_createMessage() => SuggestArticlesRequest._();
  @$core.override
  SuggestArticlesRequest createEmptyInstance() => SuggestArticlesRequest._();
  @$core.pragma('dart2js:noInline')
  static SuggestArticlesRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<SuggestArticlesRequest>(
          SuggestArticlesRequest.$_createMessage);
  static SuggestArticlesRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get title => $_getSZ(0);
  @$pb.TagNumber(1)
  set title($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasTitle() => $_has(0);
  @$pb.TagNumber(1)
  void clearTitle() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get category => $_getSZ(1);
  @$pb.TagNumber(2)
  set category($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasCategory() => $_has(1);
  @$pb.TagNumber(2)
  void clearCategory() => $_clearField(2);
}

class SuggestArticlesResponse extends $pb.GeneratedMessage {
  factory SuggestArticlesResponse({
    $core.Iterable<ArticleSummary>? articles,
  }) {
    final result = SuggestArticlesResponse._();
    if (articles != null) result.articles.addAll(articles);
    return result;
  }

  SuggestArticlesResponse._();

  factory SuggestArticlesResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SuggestArticlesResponse()..mergeFromBuffer(data, registry);
  factory SuggestArticlesResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SuggestArticlesResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'SuggestArticlesResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: SuggestArticlesResponse.$_createMessage)
    ..pPM<ArticleSummary>(1, _omitFieldNames ? '' : 'articles',
        subBuilder: ArticleSummary.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SuggestArticlesResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SuggestArticlesResponse copyWith(
          void Function(SuggestArticlesResponse) updates) =>
      super.copyWith((message) => updates(message as SuggestArticlesResponse))
          as SuggestArticlesResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use SuggestArticlesResponse() / SuggestArticlesResponse.new instead')
  static SuggestArticlesResponse create() => SuggestArticlesResponse._();
  static $pb.GeneratedMessage $_createMessage() => SuggestArticlesResponse._();
  @$core.override
  SuggestArticlesResponse createEmptyInstance() => SuggestArticlesResponse._();
  @$core.pragma('dart2js:noInline')
  static SuggestArticlesResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<SuggestArticlesResponse>(
          SuggestArticlesResponse.$_createMessage);
  static SuggestArticlesResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<ArticleSummary> get articles => $_getList(0);
}

class AddCommentRequest extends $pb.GeneratedMessage {
  factory AddCommentRequest({
    $core.String? ticketId,
    $core.String? body,
    $core.Iterable<$core.String>? attachmentIds,
  }) {
    final result = AddCommentRequest._();
    if (ticketId != null) result.ticketId = ticketId;
    if (body != null) result.body = body;
    if (attachmentIds != null) result.attachmentIds.addAll(attachmentIds);
    return result;
  }

  AddCommentRequest._();

  factory AddCommentRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      AddCommentRequest()..mergeFromBuffer(data, registry);
  factory AddCommentRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      AddCommentRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'AddCommentRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: AddCommentRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'ticketId')
    ..aOS(2, _omitFieldNames ? '' : 'body')
    ..pPS(3, _omitFieldNames ? '' : 'attachmentIds')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  AddCommentRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  AddCommentRequest copyWith(void Function(AddCommentRequest) updates) =>
      super.copyWith((message) => updates(message as AddCommentRequest))
          as AddCommentRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use AddCommentRequest() / AddCommentRequest.new instead')
  static AddCommentRequest create() => AddCommentRequest._();
  static $pb.GeneratedMessage $_createMessage() => AddCommentRequest._();
  @$core.override
  AddCommentRequest createEmptyInstance() => AddCommentRequest._();
  @$core.pragma('dart2js:noInline')
  static AddCommentRequest getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<AddCommentRequest>(
          AddCommentRequest.$_createMessage);
  static AddCommentRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get ticketId => $_getSZ(0);
  @$pb.TagNumber(1)
  set ticketId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasTicketId() => $_has(0);
  @$pb.TagNumber(1)
  void clearTicketId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get body => $_getSZ(1);
  @$pb.TagNumber(2)
  set body($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasBody() => $_has(1);
  @$pb.TagNumber(2)
  void clearBody() => $_clearField(2);

  @$pb.TagNumber(3)
  $pb.PbList<$core.String> get attachmentIds => $_getList(2);
}

class ReopenTicketRequest extends $pb.GeneratedMessage {
  factory ReopenTicketRequest({
    $core.String? ticketId,
  }) {
    final result = ReopenTicketRequest._();
    if (ticketId != null) result.ticketId = ticketId;
    return result;
  }

  ReopenTicketRequest._();

  factory ReopenTicketRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ReopenTicketRequest()..mergeFromBuffer(data, registry);
  factory ReopenTicketRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ReopenTicketRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ReopenTicketRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ReopenTicketRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'ticketId')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ReopenTicketRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ReopenTicketRequest copyWith(void Function(ReopenTicketRequest) updates) =>
      super.copyWith((message) => updates(message as ReopenTicketRequest))
          as ReopenTicketRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core
      .Deprecated('Use ReopenTicketRequest() / ReopenTicketRequest.new instead')
  static ReopenTicketRequest create() => ReopenTicketRequest._();
  static $pb.GeneratedMessage $_createMessage() => ReopenTicketRequest._();
  @$core.override
  ReopenTicketRequest createEmptyInstance() => ReopenTicketRequest._();
  @$core.pragma('dart2js:noInline')
  static ReopenTicketRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ReopenTicketRequest>(
          ReopenTicketRequest.$_createMessage);
  static ReopenTicketRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get ticketId => $_getSZ(0);
  @$pb.TagNumber(1)
  set ticketId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasTicketId() => $_has(0);
  @$pb.TagNumber(1)
  void clearTicketId() => $_clearField(1);
}

class StartAttachmentUploadRequest extends $pb.GeneratedMessage {
  factory StartAttachmentUploadRequest({
    $core.String? ticketId,
    $core.String? fileName,
    $core.String? contentType,
    $fixnum.Int64? size,
  }) {
    final result = StartAttachmentUploadRequest._();
    if (ticketId != null) result.ticketId = ticketId;
    if (fileName != null) result.fileName = fileName;
    if (contentType != null) result.contentType = contentType;
    if (size != null) result.size = size;
    return result;
  }

  StartAttachmentUploadRequest._();

  factory StartAttachmentUploadRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      StartAttachmentUploadRequest()..mergeFromBuffer(data, registry);
  factory StartAttachmentUploadRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      StartAttachmentUploadRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'StartAttachmentUploadRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: StartAttachmentUploadRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'ticketId')
    ..aOS(2, _omitFieldNames ? '' : 'fileName')
    ..aOS(3, _omitFieldNames ? '' : 'contentType')
    ..aInt64(4, _omitFieldNames ? '' : 'size')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  StartAttachmentUploadRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  StartAttachmentUploadRequest copyWith(
          void Function(StartAttachmentUploadRequest) updates) =>
      super.copyWith(
              (message) => updates(message as StartAttachmentUploadRequest))
          as StartAttachmentUploadRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use StartAttachmentUploadRequest() / StartAttachmentUploadRequest.new instead')
  static StartAttachmentUploadRequest create() =>
      StartAttachmentUploadRequest._();
  static $pb.GeneratedMessage $_createMessage() =>
      StartAttachmentUploadRequest._();
  @$core.override
  StartAttachmentUploadRequest createEmptyInstance() =>
      StartAttachmentUploadRequest._();
  @$core.pragma('dart2js:noInline')
  static StartAttachmentUploadRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<StartAttachmentUploadRequest>(
          StartAttachmentUploadRequest.$_createMessage);
  static StartAttachmentUploadRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get ticketId => $_getSZ(0);
  @$pb.TagNumber(1)
  set ticketId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasTicketId() => $_has(0);
  @$pb.TagNumber(1)
  void clearTicketId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get fileName => $_getSZ(1);
  @$pb.TagNumber(2)
  set fileName($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasFileName() => $_has(1);
  @$pb.TagNumber(2)
  void clearFileName() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get contentType => $_getSZ(2);
  @$pb.TagNumber(3)
  set contentType($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasContentType() => $_has(2);
  @$pb.TagNumber(3)
  void clearContentType() => $_clearField(3);

  @$pb.TagNumber(4)
  $fixnum.Int64 get size => $_getI64(3);
  @$pb.TagNumber(4)
  set size($fixnum.Int64 value) => $_setInt64(3, value);
  @$pb.TagNumber(4)
  $core.bool hasSize() => $_has(3);
  @$pb.TagNumber(4)
  void clearSize() => $_clearField(4);
}

class StartAttachmentUploadResponse extends $pb.GeneratedMessage {
  factory StartAttachmentUploadResponse({
    AttachmentInfo? attachment,
    $core.String? uploadUrl,
  }) {
    final result = StartAttachmentUploadResponse._();
    if (attachment != null) result.attachment = attachment;
    if (uploadUrl != null) result.uploadUrl = uploadUrl;
    return result;
  }

  StartAttachmentUploadResponse._();

  factory StartAttachmentUploadResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      StartAttachmentUploadResponse()..mergeFromBuffer(data, registry);
  factory StartAttachmentUploadResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      StartAttachmentUploadResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'StartAttachmentUploadResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: StartAttachmentUploadResponse.$_createMessage)
    ..aOM<AttachmentInfo>(1, _omitFieldNames ? '' : 'attachment',
        subBuilder: AttachmentInfo.$_createMessage)
    ..aOS(2, _omitFieldNames ? '' : 'uploadUrl')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  StartAttachmentUploadResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  StartAttachmentUploadResponse copyWith(
          void Function(StartAttachmentUploadResponse) updates) =>
      super.copyWith(
              (message) => updates(message as StartAttachmentUploadResponse))
          as StartAttachmentUploadResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use StartAttachmentUploadResponse() / StartAttachmentUploadResponse.new instead')
  static StartAttachmentUploadResponse create() =>
      StartAttachmentUploadResponse._();
  static $pb.GeneratedMessage $_createMessage() =>
      StartAttachmentUploadResponse._();
  @$core.override
  StartAttachmentUploadResponse createEmptyInstance() =>
      StartAttachmentUploadResponse._();
  @$core.pragma('dart2js:noInline')
  static StartAttachmentUploadResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<StartAttachmentUploadResponse>(
          StartAttachmentUploadResponse.$_createMessage);
  static StartAttachmentUploadResponse? _defaultInstance;

  @$pb.TagNumber(1)
  AttachmentInfo get attachment => $_getN(0);
  @$pb.TagNumber(1)
  set attachment(AttachmentInfo value) => $_setField(1, value);
  @$pb.TagNumber(1)
  $core.bool hasAttachment() => $_has(0);
  @$pb.TagNumber(1)
  void clearAttachment() => $_clearField(1);
  @$pb.TagNumber(1)
  AttachmentInfo ensureAttachment() => $_ensure(0);

  @$pb.TagNumber(2)
  $core.String get uploadUrl => $_getSZ(1);
  @$pb.TagNumber(2)
  set uploadUrl($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasUploadUrl() => $_has(1);
  @$pb.TagNumber(2)
  void clearUploadUrl() => $_clearField(2);
}

class CompleteAttachmentUploadRequest extends $pb.GeneratedMessage {
  factory CompleteAttachmentUploadRequest({
    $core.String? attachmentId,
  }) {
    final result = CompleteAttachmentUploadRequest._();
    if (attachmentId != null) result.attachmentId = attachmentId;
    return result;
  }

  CompleteAttachmentUploadRequest._();

  factory CompleteAttachmentUploadRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      CompleteAttachmentUploadRequest()..mergeFromBuffer(data, registry);
  factory CompleteAttachmentUploadRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      CompleteAttachmentUploadRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'CompleteAttachmentUploadRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: CompleteAttachmentUploadRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'attachmentId')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  CompleteAttachmentUploadRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  CompleteAttachmentUploadRequest copyWith(
          void Function(CompleteAttachmentUploadRequest) updates) =>
      super.copyWith(
              (message) => updates(message as CompleteAttachmentUploadRequest))
          as CompleteAttachmentUploadRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use CompleteAttachmentUploadRequest() / CompleteAttachmentUploadRequest.new instead')
  static CompleteAttachmentUploadRequest create() =>
      CompleteAttachmentUploadRequest._();
  static $pb.GeneratedMessage $_createMessage() =>
      CompleteAttachmentUploadRequest._();
  @$core.override
  CompleteAttachmentUploadRequest createEmptyInstance() =>
      CompleteAttachmentUploadRequest._();
  @$core.pragma('dart2js:noInline')
  static CompleteAttachmentUploadRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<CompleteAttachmentUploadRequest>(
          CompleteAttachmentUploadRequest.$_createMessage);
  static CompleteAttachmentUploadRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get attachmentId => $_getSZ(0);
  @$pb.TagNumber(1)
  set attachmentId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasAttachmentId() => $_has(0);
  @$pb.TagNumber(1)
  void clearAttachmentId() => $_clearField(1);
}

class GetAttachmentUrlRequest extends $pb.GeneratedMessage {
  factory GetAttachmentUrlRequest({
    $core.String? attachmentId,
  }) {
    final result = GetAttachmentUrlRequest._();
    if (attachmentId != null) result.attachmentId = attachmentId;
    return result;
  }

  GetAttachmentUrlRequest._();

  factory GetAttachmentUrlRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetAttachmentUrlRequest()..mergeFromBuffer(data, registry);
  factory GetAttachmentUrlRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetAttachmentUrlRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetAttachmentUrlRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetAttachmentUrlRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'attachmentId')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetAttachmentUrlRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetAttachmentUrlRequest copyWith(
          void Function(GetAttachmentUrlRequest) updates) =>
      super.copyWith((message) => updates(message as GetAttachmentUrlRequest))
          as GetAttachmentUrlRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use GetAttachmentUrlRequest() / GetAttachmentUrlRequest.new instead')
  static GetAttachmentUrlRequest create() => GetAttachmentUrlRequest._();
  static $pb.GeneratedMessage $_createMessage() => GetAttachmentUrlRequest._();
  @$core.override
  GetAttachmentUrlRequest createEmptyInstance() => GetAttachmentUrlRequest._();
  @$core.pragma('dart2js:noInline')
  static GetAttachmentUrlRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<GetAttachmentUrlRequest>(
          GetAttachmentUrlRequest.$_createMessage);
  static GetAttachmentUrlRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get attachmentId => $_getSZ(0);
  @$pb.TagNumber(1)
  set attachmentId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasAttachmentId() => $_has(0);
  @$pb.TagNumber(1)
  void clearAttachmentId() => $_clearField(1);
}

class GetAttachmentUrlResponse extends $pb.GeneratedMessage {
  factory GetAttachmentUrlResponse({
    $core.String? url,
  }) {
    final result = GetAttachmentUrlResponse._();
    if (url != null) result.url = url;
    return result;
  }

  GetAttachmentUrlResponse._();

  factory GetAttachmentUrlResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetAttachmentUrlResponse()..mergeFromBuffer(data, registry);
  factory GetAttachmentUrlResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetAttachmentUrlResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetAttachmentUrlResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetAttachmentUrlResponse.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'url')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetAttachmentUrlResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetAttachmentUrlResponse copyWith(
          void Function(GetAttachmentUrlResponse) updates) =>
      super.copyWith((message) => updates(message as GetAttachmentUrlResponse))
          as GetAttachmentUrlResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use GetAttachmentUrlResponse() / GetAttachmentUrlResponse.new instead')
  static GetAttachmentUrlResponse create() => GetAttachmentUrlResponse._();
  static $pb.GeneratedMessage $_createMessage() => GetAttachmentUrlResponse._();
  @$core.override
  GetAttachmentUrlResponse createEmptyInstance() =>
      GetAttachmentUrlResponse._();
  @$core.pragma('dart2js:noInline')
  static GetAttachmentUrlResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<GetAttachmentUrlResponse>(
          GetAttachmentUrlResponse.$_createMessage);
  static GetAttachmentUrlResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get url => $_getSZ(0);
  @$pb.TagNumber(1)
  set url($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasUrl() => $_has(0);
  @$pb.TagNumber(1)
  void clearUrl() => $_clearField(1);
}

class SearchKnowledgeRequest extends $pb.GeneratedMessage {
  factory SearchKnowledgeRequest({
    $core.String? query,
    $core.int? pageSize,
    $core.String? pageToken,
  }) {
    final result = SearchKnowledgeRequest._();
    if (query != null) result.query = query;
    if (pageSize != null) result.pageSize = pageSize;
    if (pageToken != null) result.pageToken = pageToken;
    return result;
  }

  SearchKnowledgeRequest._();

  factory SearchKnowledgeRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SearchKnowledgeRequest()..mergeFromBuffer(data, registry);
  factory SearchKnowledgeRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SearchKnowledgeRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'SearchKnowledgeRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: SearchKnowledgeRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'query')
    ..aI(2, _omitFieldNames ? '' : 'pageSize')
    ..aOS(3, _omitFieldNames ? '' : 'pageToken')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SearchKnowledgeRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SearchKnowledgeRequest copyWith(
          void Function(SearchKnowledgeRequest) updates) =>
      super.copyWith((message) => updates(message as SearchKnowledgeRequest))
          as SearchKnowledgeRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use SearchKnowledgeRequest() / SearchKnowledgeRequest.new instead')
  static SearchKnowledgeRequest create() => SearchKnowledgeRequest._();
  static $pb.GeneratedMessage $_createMessage() => SearchKnowledgeRequest._();
  @$core.override
  SearchKnowledgeRequest createEmptyInstance() => SearchKnowledgeRequest._();
  @$core.pragma('dart2js:noInline')
  static SearchKnowledgeRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<SearchKnowledgeRequest>(
          SearchKnowledgeRequest.$_createMessage);
  static SearchKnowledgeRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get query => $_getSZ(0);
  @$pb.TagNumber(1)
  set query($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasQuery() => $_has(0);
  @$pb.TagNumber(1)
  void clearQuery() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.int get pageSize => $_getIZ(1);
  @$pb.TagNumber(2)
  set pageSize($core.int value) => $_setSignedInt32(1, value);
  @$pb.TagNumber(2)
  $core.bool hasPageSize() => $_has(1);
  @$pb.TagNumber(2)
  void clearPageSize() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get pageToken => $_getSZ(2);
  @$pb.TagNumber(3)
  set pageToken($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasPageToken() => $_has(2);
  @$pb.TagNumber(3)
  void clearPageToken() => $_clearField(3);
}

class SearchKnowledgeResponse extends $pb.GeneratedMessage {
  factory SearchKnowledgeResponse({
    $core.Iterable<ArticleSummary>? articles,
    $core.String? nextPageToken,
  }) {
    final result = SearchKnowledgeResponse._();
    if (articles != null) result.articles.addAll(articles);
    if (nextPageToken != null) result.nextPageToken = nextPageToken;
    return result;
  }

  SearchKnowledgeResponse._();

  factory SearchKnowledgeResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SearchKnowledgeResponse()..mergeFromBuffer(data, registry);
  factory SearchKnowledgeResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SearchKnowledgeResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'SearchKnowledgeResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: SearchKnowledgeResponse.$_createMessage)
    ..pPM<ArticleSummary>(1, _omitFieldNames ? '' : 'articles',
        subBuilder: ArticleSummary.$_createMessage)
    ..aOS(2, _omitFieldNames ? '' : 'nextPageToken')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SearchKnowledgeResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SearchKnowledgeResponse copyWith(
          void Function(SearchKnowledgeResponse) updates) =>
      super.copyWith((message) => updates(message as SearchKnowledgeResponse))
          as SearchKnowledgeResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use SearchKnowledgeResponse() / SearchKnowledgeResponse.new instead')
  static SearchKnowledgeResponse create() => SearchKnowledgeResponse._();
  static $pb.GeneratedMessage $_createMessage() => SearchKnowledgeResponse._();
  @$core.override
  SearchKnowledgeResponse createEmptyInstance() => SearchKnowledgeResponse._();
  @$core.pragma('dart2js:noInline')
  static SearchKnowledgeResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<SearchKnowledgeResponse>(
          SearchKnowledgeResponse.$_createMessage);
  static SearchKnowledgeResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<ArticleSummary> get articles => $_getList(0);

  @$pb.TagNumber(2)
  $core.String get nextPageToken => $_getSZ(1);
  @$pb.TagNumber(2)
  set nextPageToken($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasNextPageToken() => $_has(1);
  @$pb.TagNumber(2)
  void clearNextPageToken() => $_clearField(2);
}

class GetArticleRequest extends $pb.GeneratedMessage {
  factory GetArticleRequest({
    $core.String? articleId,
  }) {
    final result = GetArticleRequest._();
    if (articleId != null) result.articleId = articleId;
    return result;
  }

  GetArticleRequest._();

  factory GetArticleRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetArticleRequest()..mergeFromBuffer(data, registry);
  factory GetArticleRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetArticleRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetArticleRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetArticleRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'articleId')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetArticleRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetArticleRequest copyWith(void Function(GetArticleRequest) updates) =>
      super.copyWith((message) => updates(message as GetArticleRequest))
          as GetArticleRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use GetArticleRequest() / GetArticleRequest.new instead')
  static GetArticleRequest create() => GetArticleRequest._();
  static $pb.GeneratedMessage $_createMessage() => GetArticleRequest._();
  @$core.override
  GetArticleRequest createEmptyInstance() => GetArticleRequest._();
  @$core.pragma('dart2js:noInline')
  static GetArticleRequest getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<GetArticleRequest>(
          GetArticleRequest.$_createMessage);
  static GetArticleRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get articleId => $_getSZ(0);
  @$pb.TagNumber(1)
  set articleId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasArticleId() => $_has(0);
  @$pb.TagNumber(1)
  void clearArticleId() => $_clearField(1);
}

class RateArticleRequest extends $pb.GeneratedMessage {
  factory RateArticleRequest({
    $core.String? articleId,
    $core.bool? helpful,
  }) {
    final result = RateArticleRequest._();
    if (articleId != null) result.articleId = articleId;
    if (helpful != null) result.helpful = helpful;
    return result;
  }

  RateArticleRequest._();

  factory RateArticleRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      RateArticleRequest()..mergeFromBuffer(data, registry);
  factory RateArticleRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      RateArticleRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'RateArticleRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: RateArticleRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'articleId')
    ..aOB(2, _omitFieldNames ? '' : 'helpful')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  RateArticleRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  RateArticleRequest copyWith(void Function(RateArticleRequest) updates) =>
      super.copyWith((message) => updates(message as RateArticleRequest))
          as RateArticleRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use RateArticleRequest() / RateArticleRequest.new instead')
  static RateArticleRequest create() => RateArticleRequest._();
  static $pb.GeneratedMessage $_createMessage() => RateArticleRequest._();
  @$core.override
  RateArticleRequest createEmptyInstance() => RateArticleRequest._();
  @$core.pragma('dart2js:noInline')
  static RateArticleRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<RateArticleRequest>(
          RateArticleRequest.$_createMessage);
  static RateArticleRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get articleId => $_getSZ(0);
  @$pb.TagNumber(1)
  set articleId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasArticleId() => $_has(0);
  @$pb.TagNumber(1)
  void clearArticleId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.bool get helpful => $_getBF(1);
  @$pb.TagNumber(2)
  set helpful($core.bool value) => $_setBool(1, value);
  @$pb.TagNumber(2)
  $core.bool hasHelpful() => $_has(1);
  @$pb.TagNumber(2)
  void clearHelpful() => $_clearField(2);
}

class ListMyAssetsRequest extends $pb.GeneratedMessage {
  factory ListMyAssetsRequest() => ListMyAssetsRequest._();

  ListMyAssetsRequest._();

  factory ListMyAssetsRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyAssetsRequest()..mergeFromBuffer(data, registry);
  factory ListMyAssetsRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyAssetsRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ListMyAssetsRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ListMyAssetsRequest.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyAssetsRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyAssetsRequest copyWith(void Function(ListMyAssetsRequest) updates) =>
      super.copyWith((message) => updates(message as ListMyAssetsRequest))
          as ListMyAssetsRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core
      .Deprecated('Use ListMyAssetsRequest() / ListMyAssetsRequest.new instead')
  static ListMyAssetsRequest create() => ListMyAssetsRequest._();
  static $pb.GeneratedMessage $_createMessage() => ListMyAssetsRequest._();
  @$core.override
  ListMyAssetsRequest createEmptyInstance() => ListMyAssetsRequest._();
  @$core.pragma('dart2js:noInline')
  static ListMyAssetsRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ListMyAssetsRequest>(
          ListMyAssetsRequest.$_createMessage);
  static ListMyAssetsRequest? _defaultInstance;
}

class ListMyAssetsResponse extends $pb.GeneratedMessage {
  factory ListMyAssetsResponse({
    $core.Iterable<AssetCard>? assets,
  }) {
    final result = ListMyAssetsResponse._();
    if (assets != null) result.assets.addAll(assets);
    return result;
  }

  ListMyAssetsResponse._();

  factory ListMyAssetsResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyAssetsResponse()..mergeFromBuffer(data, registry);
  factory ListMyAssetsResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListMyAssetsResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ListMyAssetsResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ListMyAssetsResponse.$_createMessage)
    ..pPM<AssetCard>(1, _omitFieldNames ? '' : 'assets',
        subBuilder: AssetCard.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyAssetsResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListMyAssetsResponse copyWith(void Function(ListMyAssetsResponse) updates) =>
      super.copyWith((message) => updates(message as ListMyAssetsResponse))
          as ListMyAssetsResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use ListMyAssetsResponse() / ListMyAssetsResponse.new instead')
  static ListMyAssetsResponse create() => ListMyAssetsResponse._();
  static $pb.GeneratedMessage $_createMessage() => ListMyAssetsResponse._();
  @$core.override
  ListMyAssetsResponse createEmptyInstance() => ListMyAssetsResponse._();
  @$core.pragma('dart2js:noInline')
  static ListMyAssetsResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ListMyAssetsResponse>(
          ListMyAssetsResponse.$_createMessage);
  static ListMyAssetsResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<AssetCard> get assets => $_getList(0);
}

class GetAssetRequest extends $pb.GeneratedMessage {
  factory GetAssetRequest({
    $core.String? assetId,
  }) {
    final result = GetAssetRequest._();
    if (assetId != null) result.assetId = assetId;
    return result;
  }

  GetAssetRequest._();

  factory GetAssetRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetAssetRequest()..mergeFromBuffer(data, registry);
  factory GetAssetRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetAssetRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetAssetRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetAssetRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'assetId')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetAssetRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetAssetRequest copyWith(void Function(GetAssetRequest) updates) =>
      super.copyWith((message) => updates(message as GetAssetRequest))
          as GetAssetRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use GetAssetRequest() / GetAssetRequest.new instead')
  static GetAssetRequest create() => GetAssetRequest._();
  static $pb.GeneratedMessage $_createMessage() => GetAssetRequest._();
  @$core.override
  GetAssetRequest createEmptyInstance() => GetAssetRequest._();
  @$core.pragma('dart2js:noInline')
  static GetAssetRequest getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<GetAssetRequest>(
          GetAssetRequest.$_createMessage);
  static GetAssetRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get assetId => $_getSZ(0);
  @$pb.TagNumber(1)
  set assetId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasAssetId() => $_has(0);
  @$pb.TagNumber(1)
  void clearAssetId() => $_clearField(1);
}

class ReportAssetProblemRequest extends $pb.GeneratedMessage {
  factory ReportAssetProblemRequest({
    $core.String? assetId,
    $core.String? title,
    $core.String? description,
  }) {
    final result = ReportAssetProblemRequest._();
    if (assetId != null) result.assetId = assetId;
    if (title != null) result.title = title;
    if (description != null) result.description = description;
    return result;
  }

  ReportAssetProblemRequest._();

  factory ReportAssetProblemRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ReportAssetProblemRequest()..mergeFromBuffer(data, registry);
  factory ReportAssetProblemRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ReportAssetProblemRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ReportAssetProblemRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ReportAssetProblemRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'assetId')
    ..aOS(2, _omitFieldNames ? '' : 'title')
    ..aOS(3, _omitFieldNames ? '' : 'description')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ReportAssetProblemRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ReportAssetProblemRequest copyWith(
          void Function(ReportAssetProblemRequest) updates) =>
      super.copyWith((message) => updates(message as ReportAssetProblemRequest))
          as ReportAssetProblemRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use ReportAssetProblemRequest() / ReportAssetProblemRequest.new instead')
  static ReportAssetProblemRequest create() => ReportAssetProblemRequest._();
  static $pb.GeneratedMessage $_createMessage() =>
      ReportAssetProblemRequest._();
  @$core.override
  ReportAssetProblemRequest createEmptyInstance() =>
      ReportAssetProblemRequest._();
  @$core.pragma('dart2js:noInline')
  static ReportAssetProblemRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ReportAssetProblemRequest>(
          ReportAssetProblemRequest.$_createMessage);
  static ReportAssetProblemRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get assetId => $_getSZ(0);
  @$pb.TagNumber(1)
  set assetId($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasAssetId() => $_has(0);
  @$pb.TagNumber(1)
  void clearAssetId() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get title => $_getSZ(1);
  @$pb.TagNumber(2)
  set title($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasTitle() => $_has(1);
  @$pb.TagNumber(2)
  void clearTitle() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get description => $_getSZ(2);
  @$pb.TagNumber(3)
  set description($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasDescription() => $_has(2);
  @$pb.TagNumber(3)
  void clearDescription() => $_clearField(3);
}

class ListNotificationsRequest extends $pb.GeneratedMessage {
  factory ListNotificationsRequest({
    $core.int? pageSize,
    $core.String? pageToken,
    $core.bool? unreadOnly,
  }) {
    final result = ListNotificationsRequest._();
    if (pageSize != null) result.pageSize = pageSize;
    if (pageToken != null) result.pageToken = pageToken;
    if (unreadOnly != null) result.unreadOnly = unreadOnly;
    return result;
  }

  ListNotificationsRequest._();

  factory ListNotificationsRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListNotificationsRequest()..mergeFromBuffer(data, registry);
  factory ListNotificationsRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListNotificationsRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ListNotificationsRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ListNotificationsRequest.$_createMessage)
    ..aI(1, _omitFieldNames ? '' : 'pageSize')
    ..aOS(2, _omitFieldNames ? '' : 'pageToken')
    ..aOB(3, _omitFieldNames ? '' : 'unreadOnly')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListNotificationsRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListNotificationsRequest copyWith(
          void Function(ListNotificationsRequest) updates) =>
      super.copyWith((message) => updates(message as ListNotificationsRequest))
          as ListNotificationsRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use ListNotificationsRequest() / ListNotificationsRequest.new instead')
  static ListNotificationsRequest create() => ListNotificationsRequest._();
  static $pb.GeneratedMessage $_createMessage() => ListNotificationsRequest._();
  @$core.override
  ListNotificationsRequest createEmptyInstance() =>
      ListNotificationsRequest._();
  @$core.pragma('dart2js:noInline')
  static ListNotificationsRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ListNotificationsRequest>(
          ListNotificationsRequest.$_createMessage);
  static ListNotificationsRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.int get pageSize => $_getIZ(0);
  @$pb.TagNumber(1)
  set pageSize($core.int value) => $_setSignedInt32(0, value);
  @$pb.TagNumber(1)
  $core.bool hasPageSize() => $_has(0);
  @$pb.TagNumber(1)
  void clearPageSize() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get pageToken => $_getSZ(1);
  @$pb.TagNumber(2)
  set pageToken($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasPageToken() => $_has(1);
  @$pb.TagNumber(2)
  void clearPageToken() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.bool get unreadOnly => $_getBF(2);
  @$pb.TagNumber(3)
  set unreadOnly($core.bool value) => $_setBool(2, value);
  @$pb.TagNumber(3)
  $core.bool hasUnreadOnly() => $_has(2);
  @$pb.TagNumber(3)
  void clearUnreadOnly() => $_clearField(3);
}

class ListNotificationsResponse extends $pb.GeneratedMessage {
  factory ListNotificationsResponse({
    $core.Iterable<InboxItem>? items,
    $core.String? nextPageToken,
    $core.int? unreadCount,
  }) {
    final result = ListNotificationsResponse._();
    if (items != null) result.items.addAll(items);
    if (nextPageToken != null) result.nextPageToken = nextPageToken;
    if (unreadCount != null) result.unreadCount = unreadCount;
    return result;
  }

  ListNotificationsResponse._();

  factory ListNotificationsResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListNotificationsResponse()..mergeFromBuffer(data, registry);
  factory ListNotificationsResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      ListNotificationsResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'ListNotificationsResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: ListNotificationsResponse.$_createMessage)
    ..pPM<InboxItem>(1, _omitFieldNames ? '' : 'items',
        subBuilder: InboxItem.$_createMessage)
    ..aOS(2, _omitFieldNames ? '' : 'nextPageToken')
    ..aI(3, _omitFieldNames ? '' : 'unreadCount')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListNotificationsResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  ListNotificationsResponse copyWith(
          void Function(ListNotificationsResponse) updates) =>
      super.copyWith((message) => updates(message as ListNotificationsResponse))
          as ListNotificationsResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use ListNotificationsResponse() / ListNotificationsResponse.new instead')
  static ListNotificationsResponse create() => ListNotificationsResponse._();
  static $pb.GeneratedMessage $_createMessage() =>
      ListNotificationsResponse._();
  @$core.override
  ListNotificationsResponse createEmptyInstance() =>
      ListNotificationsResponse._();
  @$core.pragma('dart2js:noInline')
  static ListNotificationsResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<ListNotificationsResponse>(
          ListNotificationsResponse.$_createMessage);
  static ListNotificationsResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<InboxItem> get items => $_getList(0);

  @$pb.TagNumber(2)
  $core.String get nextPageToken => $_getSZ(1);
  @$pb.TagNumber(2)
  set nextPageToken($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasNextPageToken() => $_has(1);
  @$pb.TagNumber(2)
  void clearNextPageToken() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.int get unreadCount => $_getIZ(2);
  @$pb.TagNumber(3)
  set unreadCount($core.int value) => $_setSignedInt32(2, value);
  @$pb.TagNumber(3)
  $core.bool hasUnreadCount() => $_has(2);
  @$pb.TagNumber(3)
  void clearUnreadCount() => $_clearField(3);
}

class MarkReadRequest extends $pb.GeneratedMessage {
  factory MarkReadRequest({
    $core.Iterable<$core.String>? ids,
  }) {
    final result = MarkReadRequest._();
    if (ids != null) result.ids.addAll(ids);
    return result;
  }

  MarkReadRequest._();

  factory MarkReadRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      MarkReadRequest()..mergeFromBuffer(data, registry);
  factory MarkReadRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      MarkReadRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'MarkReadRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: MarkReadRequest.$_createMessage)
    ..pPS(1, _omitFieldNames ? '' : 'ids')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  MarkReadRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  MarkReadRequest copyWith(void Function(MarkReadRequest) updates) =>
      super.copyWith((message) => updates(message as MarkReadRequest))
          as MarkReadRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use MarkReadRequest() / MarkReadRequest.new instead')
  static MarkReadRequest create() => MarkReadRequest._();
  static $pb.GeneratedMessage $_createMessage() => MarkReadRequest._();
  @$core.override
  MarkReadRequest createEmptyInstance() => MarkReadRequest._();
  @$core.pragma('dart2js:noInline')
  static MarkReadRequest getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<MarkReadRequest>(
          MarkReadRequest.$_createMessage);
  static MarkReadRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $pb.PbList<$core.String> get ids => $_getList(0);
}

class MarkReadResponse extends $pb.GeneratedMessage {
  factory MarkReadResponse({
    $core.int? marked,
  }) {
    final result = MarkReadResponse._();
    if (marked != null) result.marked = marked;
    return result;
  }

  MarkReadResponse._();

  factory MarkReadResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      MarkReadResponse()..mergeFromBuffer(data, registry);
  factory MarkReadResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      MarkReadResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'MarkReadResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: MarkReadResponse.$_createMessage)
    ..aI(1, _omitFieldNames ? '' : 'marked')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  MarkReadResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  MarkReadResponse copyWith(void Function(MarkReadResponse) updates) =>
      super.copyWith((message) => updates(message as MarkReadResponse))
          as MarkReadResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use MarkReadResponse() / MarkReadResponse.new instead')
  static MarkReadResponse create() => MarkReadResponse._();
  static $pb.GeneratedMessage $_createMessage() => MarkReadResponse._();
  @$core.override
  MarkReadResponse createEmptyInstance() => MarkReadResponse._();
  @$core.pragma('dart2js:noInline')
  static MarkReadResponse getDefault() =>
      _defaultInstance ??= $pb.GeneratedMessage.$_defaultFor<MarkReadResponse>(
          MarkReadResponse.$_createMessage);
  static MarkReadResponse? _defaultInstance;

  @$pb.TagNumber(1)
  $core.int get marked => $_getIZ(0);
  @$pb.TagNumber(1)
  set marked($core.int value) => $_setSignedInt32(0, value);
  @$pb.TagNumber(1)
  $core.bool hasMarked() => $_has(0);
  @$pb.TagNumber(1)
  void clearMarked() => $_clearField(1);
}

class MarkAllReadRequest extends $pb.GeneratedMessage {
  factory MarkAllReadRequest() => MarkAllReadRequest._();

  MarkAllReadRequest._();

  factory MarkAllReadRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      MarkAllReadRequest()..mergeFromBuffer(data, registry);
  factory MarkAllReadRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      MarkAllReadRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'MarkAllReadRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: MarkAllReadRequest.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  MarkAllReadRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  MarkAllReadRequest copyWith(void Function(MarkAllReadRequest) updates) =>
      super.copyWith((message) => updates(message as MarkAllReadRequest))
          as MarkAllReadRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated('Use MarkAllReadRequest() / MarkAllReadRequest.new instead')
  static MarkAllReadRequest create() => MarkAllReadRequest._();
  static $pb.GeneratedMessage $_createMessage() => MarkAllReadRequest._();
  @$core.override
  MarkAllReadRequest createEmptyInstance() => MarkAllReadRequest._();
  @$core.pragma('dart2js:noInline')
  static MarkAllReadRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<MarkAllReadRequest>(
          MarkAllReadRequest.$_createMessage);
  static MarkAllReadRequest? _defaultInstance;
}

class RegisterDeviceRequest extends $pb.GeneratedMessage {
  factory RegisterDeviceRequest({
    $core.String? platform,
    $core.String? pushToken,
    $core.String? appVersion,
  }) {
    final result = RegisterDeviceRequest._();
    if (platform != null) result.platform = platform;
    if (pushToken != null) result.pushToken = pushToken;
    if (appVersion != null) result.appVersion = appVersion;
    return result;
  }

  RegisterDeviceRequest._();

  factory RegisterDeviceRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      RegisterDeviceRequest()..mergeFromBuffer(data, registry);
  factory RegisterDeviceRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      RegisterDeviceRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'RegisterDeviceRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: RegisterDeviceRequest.$_createMessage)
    ..aOS(1, _omitFieldNames ? '' : 'platform')
    ..aOS(2, _omitFieldNames ? '' : 'pushToken')
    ..aOS(3, _omitFieldNames ? '' : 'appVersion')
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  RegisterDeviceRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  RegisterDeviceRequest copyWith(
          void Function(RegisterDeviceRequest) updates) =>
      super.copyWith((message) => updates(message as RegisterDeviceRequest))
          as RegisterDeviceRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use RegisterDeviceRequest() / RegisterDeviceRequest.new instead')
  static RegisterDeviceRequest create() => RegisterDeviceRequest._();
  static $pb.GeneratedMessage $_createMessage() => RegisterDeviceRequest._();
  @$core.override
  RegisterDeviceRequest createEmptyInstance() => RegisterDeviceRequest._();
  @$core.pragma('dart2js:noInline')
  static RegisterDeviceRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<RegisterDeviceRequest>(
          RegisterDeviceRequest.$_createMessage);
  static RegisterDeviceRequest? _defaultInstance;

  @$pb.TagNumber(1)
  $core.String get platform => $_getSZ(0);
  @$pb.TagNumber(1)
  set platform($core.String value) => $_setString(0, value);
  @$pb.TagNumber(1)
  $core.bool hasPlatform() => $_has(0);
  @$pb.TagNumber(1)
  void clearPlatform() => $_clearField(1);

  @$pb.TagNumber(2)
  $core.String get pushToken => $_getSZ(1);
  @$pb.TagNumber(2)
  set pushToken($core.String value) => $_setString(1, value);
  @$pb.TagNumber(2)
  $core.bool hasPushToken() => $_has(1);
  @$pb.TagNumber(2)
  void clearPushToken() => $_clearField(2);

  @$pb.TagNumber(3)
  $core.String get appVersion => $_getSZ(2);
  @$pb.TagNumber(3)
  set appVersion($core.String value) => $_setString(2, value);
  @$pb.TagNumber(3)
  $core.bool hasAppVersion() => $_has(2);
  @$pb.TagNumber(3)
  void clearAppVersion() => $_clearField(3);
}

class RegisterDeviceResponse extends $pb.GeneratedMessage {
  factory RegisterDeviceResponse() => RegisterDeviceResponse._();

  RegisterDeviceResponse._();

  factory RegisterDeviceResponse.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      RegisterDeviceResponse()..mergeFromBuffer(data, registry);
  factory RegisterDeviceResponse.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      RegisterDeviceResponse()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'RegisterDeviceResponse',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: RegisterDeviceResponse.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  RegisterDeviceResponse clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  RegisterDeviceResponse copyWith(
          void Function(RegisterDeviceResponse) updates) =>
      super.copyWith((message) => updates(message as RegisterDeviceResponse))
          as RegisterDeviceResponse;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use RegisterDeviceResponse() / RegisterDeviceResponse.new instead')
  static RegisterDeviceResponse create() => RegisterDeviceResponse._();
  static $pb.GeneratedMessage $_createMessage() => RegisterDeviceResponse._();
  @$core.override
  RegisterDeviceResponse createEmptyInstance() => RegisterDeviceResponse._();
  @$core.pragma('dart2js:noInline')
  static RegisterDeviceResponse getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<RegisterDeviceResponse>(
          RegisterDeviceResponse.$_createMessage);
  static RegisterDeviceResponse? _defaultInstance;
}

class GetPreferencesRequest extends $pb.GeneratedMessage {
  factory GetPreferencesRequest() => GetPreferencesRequest._();

  GetPreferencesRequest._();

  factory GetPreferencesRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetPreferencesRequest()..mergeFromBuffer(data, registry);
  factory GetPreferencesRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      GetPreferencesRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'GetPreferencesRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: GetPreferencesRequest.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetPreferencesRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  GetPreferencesRequest copyWith(
          void Function(GetPreferencesRequest) updates) =>
      super.copyWith((message) => updates(message as GetPreferencesRequest))
          as GetPreferencesRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use GetPreferencesRequest() / GetPreferencesRequest.new instead')
  static GetPreferencesRequest create() => GetPreferencesRequest._();
  static $pb.GeneratedMessage $_createMessage() => GetPreferencesRequest._();
  @$core.override
  GetPreferencesRequest createEmptyInstance() => GetPreferencesRequest._();
  @$core.pragma('dart2js:noInline')
  static GetPreferencesRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<GetPreferencesRequest>(
          GetPreferencesRequest.$_createMessage);
  static GetPreferencesRequest? _defaultInstance;
}

class SetPreferencesRequest extends $pb.GeneratedMessage {
  factory SetPreferencesRequest({
    Settings? settings,
  }) {
    final result = SetPreferencesRequest._();
    if (settings != null) result.settings = settings;
    return result;
  }

  SetPreferencesRequest._();

  factory SetPreferencesRequest.fromBuffer($core.List<$core.int> data,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SetPreferencesRequest()..mergeFromBuffer(data, registry);
  factory SetPreferencesRequest.fromJson($core.String json,
          [$pb.ExtensionRegistry registry = $pb.ExtensionRegistry.EMPTY]) =>
      SetPreferencesRequest()..mergeFromJson(json, registry);

  static final $pb.BuilderInfo _i = $pb.BuilderInfo(
      _omitMessageNames ? '' : 'SetPreferencesRequest',
      package:
          const $pb.PackageName(_omitMessageNames ? '' : 'mobilegateway.v1'),
      createEmptyInstance: SetPreferencesRequest.$_createMessage)
    ..aOM<Settings>(1, _omitFieldNames ? '' : 'settings',
        subBuilder: Settings.$_createMessage)
    ..hasRequiredFields = false;

  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SetPreferencesRequest clone() => deepCopy();
  @$core.Deprecated('See https://github.com/google/protobuf.dart/issues/998.')
  SetPreferencesRequest copyWith(
          void Function(SetPreferencesRequest) updates) =>
      super.copyWith((message) => updates(message as SetPreferencesRequest))
          as SetPreferencesRequest;

  @$core.override
  $pb.BuilderInfo get info_ => _i;

  @$core.pragma('dart2js:noInline')
  @$core.Deprecated(
      'Use SetPreferencesRequest() / SetPreferencesRequest.new instead')
  static SetPreferencesRequest create() => SetPreferencesRequest._();
  static $pb.GeneratedMessage $_createMessage() => SetPreferencesRequest._();
  @$core.override
  SetPreferencesRequest createEmptyInstance() => SetPreferencesRequest._();
  @$core.pragma('dart2js:noInline')
  static SetPreferencesRequest getDefault() => _defaultInstance ??=
      $pb.GeneratedMessage.$_defaultFor<SetPreferencesRequest>(
          SetPreferencesRequest.$_createMessage);
  static SetPreferencesRequest? _defaultInstance;

  @$pb.TagNumber(1)
  Settings get settings => $_getN(0);
  @$pb.TagNumber(1)
  set settings(Settings value) => $_setField(1, value);
  @$pb.TagNumber(1)
  $core.bool hasSettings() => $_has(0);
  @$pb.TagNumber(1)
  void clearSettings() => $_clearField(1);
  @$pb.TagNumber(1)
  Settings ensureSettings() => $_ensure(0);
}

class MobileGatewayServiceApi {
  final $pb.RpcClient _client;

  MobileGatewayServiceApi(this._client);

  $async.Future<GetHomeResponse> getHome(
          $pb.ClientContext? ctx, GetHomeRequest request) =>
      _client.invoke<GetHomeResponse>(
          ctx, 'MobileGatewayService', 'GetHome', request, GetHomeResponse());
  $async.Future<ListMyTicketsResponse> listMyTickets(
          $pb.ClientContext? ctx, ListMyTicketsRequest request) =>
      _client.invoke<ListMyTicketsResponse>(ctx, 'MobileGatewayService',
          'ListMyTickets', request, ListMyTicketsResponse());
  $async.Future<GetTicketDetailResponse> getTicketDetail(
          $pb.ClientContext? ctx, GetTicketDetailRequest request) =>
      _client.invoke<GetTicketDetailResponse>(ctx, 'MobileGatewayService',
          'GetTicketDetail', request, GetTicketDetailResponse());
  $async.Future<CreateTicketResponse> createTicket(
          $pb.ClientContext? ctx, CreateTicketRequest request) =>
      _client.invoke<CreateTicketResponse>(ctx, 'MobileGatewayService',
          'CreateTicket', request, CreateTicketResponse());
  $async.Future<SuggestArticlesResponse> suggestArticles(
          $pb.ClientContext? ctx, SuggestArticlesRequest request) =>
      _client.invoke<SuggestArticlesResponse>(ctx, 'MobileGatewayService',
          'SuggestArticles', request, SuggestArticlesResponse());
  $async.Future<TicketComment> addComment(
          $pb.ClientContext? ctx, AddCommentRequest request) =>
      _client.invoke<TicketComment>(
          ctx, 'MobileGatewayService', 'AddComment', request, TicketComment());
  $async.Future<TicketSummary> reopenTicket(
          $pb.ClientContext? ctx, ReopenTicketRequest request) =>
      _client.invoke<TicketSummary>(ctx, 'MobileGatewayService', 'ReopenTicket',
          request, TicketSummary());
  $async.Future<StartAttachmentUploadResponse> startAttachmentUpload(
          $pb.ClientContext? ctx, StartAttachmentUploadRequest request) =>
      _client.invoke<StartAttachmentUploadResponse>(ctx, 'MobileGatewayService',
          'StartAttachmentUpload', request, StartAttachmentUploadResponse());
  $async.Future<AttachmentInfo> completeAttachmentUpload(
          $pb.ClientContext? ctx, CompleteAttachmentUploadRequest request) =>
      _client.invoke<AttachmentInfo>(ctx, 'MobileGatewayService',
          'CompleteAttachmentUpload', request, AttachmentInfo());
  $async.Future<GetAttachmentUrlResponse> getAttachmentUrl(
          $pb.ClientContext? ctx, GetAttachmentUrlRequest request) =>
      _client.invoke<GetAttachmentUrlResponse>(ctx, 'MobileGatewayService',
          'GetAttachmentUrl', request, GetAttachmentUrlResponse());
  $async.Future<SearchKnowledgeResponse> searchKnowledge(
          $pb.ClientContext? ctx, SearchKnowledgeRequest request) =>
      _client.invoke<SearchKnowledgeResponse>(ctx, 'MobileGatewayService',
          'SearchKnowledge', request, SearchKnowledgeResponse());
  $async.Future<Article> getArticle(
          $pb.ClientContext? ctx, GetArticleRequest request) =>
      _client.invoke<Article>(
          ctx, 'MobileGatewayService', 'GetArticle', request, Article());
  $async.Future<Article> rateArticle(
          $pb.ClientContext? ctx, RateArticleRequest request) =>
      _client.invoke<Article>(
          ctx, 'MobileGatewayService', 'RateArticle', request, Article());
  $async.Future<ListMyAssetsResponse> listMyAssets(
          $pb.ClientContext? ctx, ListMyAssetsRequest request) =>
      _client.invoke<ListMyAssetsResponse>(ctx, 'MobileGatewayService',
          'ListMyAssets', request, ListMyAssetsResponse());
  $async.Future<AssetCard> getAsset(
          $pb.ClientContext? ctx, GetAssetRequest request) =>
      _client.invoke<AssetCard>(
          ctx, 'MobileGatewayService', 'GetAsset', request, AssetCard());
  $async.Future<TicketSummary> reportAssetProblem(
          $pb.ClientContext? ctx, ReportAssetProblemRequest request) =>
      _client.invoke<TicketSummary>(ctx, 'MobileGatewayService',
          'ReportAssetProblem', request, TicketSummary());
  $async.Future<ListNotificationsResponse> listNotifications(
          $pb.ClientContext? ctx, ListNotificationsRequest request) =>
      _client.invoke<ListNotificationsResponse>(ctx, 'MobileGatewayService',
          'ListNotifications', request, ListNotificationsResponse());
  $async.Future<MarkReadResponse> markRead(
          $pb.ClientContext? ctx, MarkReadRequest request) =>
      _client.invoke<MarkReadResponse>(
          ctx, 'MobileGatewayService', 'MarkRead', request, MarkReadResponse());
  $async.Future<MarkReadResponse> markAllRead(
          $pb.ClientContext? ctx, MarkAllReadRequest request) =>
      _client.invoke<MarkReadResponse>(ctx, 'MobileGatewayService',
          'MarkAllRead', request, MarkReadResponse());
  $async.Future<RegisterDeviceResponse> registerDevice(
          $pb.ClientContext? ctx, RegisterDeviceRequest request) =>
      _client.invoke<RegisterDeviceResponse>(ctx, 'MobileGatewayService',
          'RegisterDevice', request, RegisterDeviceResponse());
  $async.Future<Settings> getPreferences(
          $pb.ClientContext? ctx, GetPreferencesRequest request) =>
      _client.invoke<Settings>(
          ctx, 'MobileGatewayService', 'GetPreferences', request, Settings());
  $async.Future<Settings> setPreferences(
          $pb.ClientContext? ctx, SetPreferencesRequest request) =>
      _client.invoke<Settings>(
          ctx, 'MobileGatewayService', 'SetPreferences', request, Settings());
}

const $core.bool _omitFieldNames =
    $core.bool.fromEnvironment('protobuf.omit_field_names');
const $core.bool _omitMessageNames =
    $core.bool.fromEnvironment('protobuf.omit_message_names');
