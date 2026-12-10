// This is a generated file - do not edit.
//
// Generated from mobilegateway/v1/mobilegateway.proto.

// @dart = 3.3

// ignore_for_file: annotate_overrides, camel_case_types, comment_references
// ignore_for_file: constant_identifier_names
// ignore_for_file: curly_braces_in_flow_control_structures
// ignore_for_file: deprecated_member_use_from_same_package, library_prefixes
// ignore_for_file: non_constant_identifier_names, prefer_relative_imports
// ignore_for_file: unused_import

import 'dart:convert' as $convert;
import 'dart:core' as $core;
import 'dart:typed_data' as $typed_data;

import 'package:protobuf/well_known_types/google/protobuf/timestamp.pbjson.dart'
    as $0;

@$core.Deprecated('Use ticketSummaryDescriptor instead')
const TicketSummary$json = {
  '1': 'TicketSummary',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'title', '3': 2, '4': 1, '5': 9, '10': 'title'},
    {'1': 'status', '3': 3, '4': 1, '5': 9, '10': 'status'},
    {'1': 'status_label', '3': 4, '4': 1, '5': 9, '10': 'statusLabel'},
    {'1': 'priority', '3': 5, '4': 1, '5': 9, '10': 'priority'},
    {'1': 'category', '3': 6, '4': 1, '5': 9, '10': 'category'},
    {
      '1': 'sla_due',
      '3': 7,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'slaDue'
    },
    {'1': 'sla_breached', '3': 8, '4': 1, '5': 8, '10': 'slaBreached'},
    {
      '1': 'updated_at',
      '3': 9,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'updatedAt'
    },
  ],
};

/// Descriptor for `TicketSummary`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List ticketSummaryDescriptor = $convert.base64Decode(
    'Cg1UaWNrZXRTdW1tYXJ5Eg4KAmlkGAEgASgJUgJpZBIUCgV0aXRsZRgCIAEoCVIFdGl0bGUSFg'
    'oGc3RhdHVzGAMgASgJUgZzdGF0dXMSIQoMc3RhdHVzX2xhYmVsGAQgASgJUgtzdGF0dXNMYWJl'
    'bBIaCghwcmlvcml0eRgFIAEoCVIIcHJpb3JpdHkSGgoIY2F0ZWdvcnkYBiABKAlSCGNhdGVnb3'
    'J5EjMKB3NsYV9kdWUYByABKAsyGi5nb29nbGUucHJvdG9idWYuVGltZXN0YW1wUgZzbGFEdWUS'
    'IQoMc2xhX2JyZWFjaGVkGAggASgIUgtzbGFCcmVhY2hlZBI5Cgp1cGRhdGVkX2F0GAkgASgLMh'
    'ouZ29vZ2xlLnByb3RvYnVmLlRpbWVzdGFtcFIJdXBkYXRlZEF0');

@$core.Deprecated('Use articleSummaryDescriptor instead')
const ArticleSummary$json = {
  '1': 'ArticleSummary',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'title', '3': 2, '4': 1, '5': 9, '10': 'title'},
    {'1': 'category', '3': 3, '4': 1, '5': 9, '10': 'category'},
    {'1': 'helpful', '3': 4, '4': 1, '5': 5, '10': 'helpful'},
    {
      '1': 'updated_at',
      '3': 5,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'updatedAt'
    },
  ],
};

/// Descriptor for `ArticleSummary`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List articleSummaryDescriptor = $convert.base64Decode(
    'Cg5BcnRpY2xlU3VtbWFyeRIOCgJpZBgBIAEoCVICaWQSFAoFdGl0bGUYAiABKAlSBXRpdGxlEh'
    'oKCGNhdGVnb3J5GAMgASgJUghjYXRlZ29yeRIYCgdoZWxwZnVsGAQgASgFUgdoZWxwZnVsEjkK'
    'CnVwZGF0ZWRfYXQYBSABKAsyGi5nb29nbGUucHJvdG9idWYuVGltZXN0YW1wUgl1cGRhdGVkQX'
    'Q=');

@$core.Deprecated('Use articleDescriptor instead')
const Article$json = {
  '1': 'Article',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'title', '3': 2, '4': 1, '5': 9, '10': 'title'},
    {'1': 'body', '3': 3, '4': 1, '5': 9, '10': 'body'},
    {'1': 'category', '3': 4, '4': 1, '5': 9, '10': 'category'},
    {'1': 'tags', '3': 5, '4': 3, '5': 9, '10': 'tags'},
    {'1': 'helpful', '3': 6, '4': 1, '5': 5, '10': 'helpful'},
    {'1': 'unhelpful', '3': 7, '4': 1, '5': 5, '10': 'unhelpful'},
    {
      '1': 'updated_at',
      '3': 8,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'updatedAt'
    },
  ],
};

/// Descriptor for `Article`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List articleDescriptor = $convert.base64Decode(
    'CgdBcnRpY2xlEg4KAmlkGAEgASgJUgJpZBIUCgV0aXRsZRgCIAEoCVIFdGl0bGUSEgoEYm9keR'
    'gDIAEoCVIEYm9keRIaCghjYXRlZ29yeRgEIAEoCVIIY2F0ZWdvcnkSEgoEdGFncxgFIAMoCVIE'
    'dGFncxIYCgdoZWxwZnVsGAYgASgFUgdoZWxwZnVsEhwKCXVuaGVscGZ1bBgHIAEoBVIJdW5oZW'
    'xwZnVsEjkKCnVwZGF0ZWRfYXQYCCABKAsyGi5nb29nbGUucHJvdG9idWYuVGltZXN0YW1wUgl1'
    'cGRhdGVkQXQ=');

@$core.Deprecated('Use attachmentInfoDescriptor instead')
const AttachmentInfo$json = {
  '1': 'AttachmentInfo',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'file_name', '3': 2, '4': 1, '5': 9, '10': 'fileName'},
    {'1': 'content_type', '3': 3, '4': 1, '5': 9, '10': 'contentType'},
    {'1': 'size', '3': 4, '4': 1, '5': 3, '10': 'size'},
    {'1': 'scan_status', '3': 5, '4': 1, '5': 9, '10': 'scanStatus'},
    {'1': 'downloadable', '3': 6, '4': 1, '5': 8, '10': 'downloadable'},
  ],
};

/// Descriptor for `AttachmentInfo`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List attachmentInfoDescriptor = $convert.base64Decode(
    'Cg5BdHRhY2htZW50SW5mbxIOCgJpZBgBIAEoCVICaWQSGwoJZmlsZV9uYW1lGAIgASgJUghmaW'
    'xlTmFtZRIhCgxjb250ZW50X3R5cGUYAyABKAlSC2NvbnRlbnRUeXBlEhIKBHNpemUYBCABKANS'
    'BHNpemUSHwoLc2Nhbl9zdGF0dXMYBSABKAlSCnNjYW5TdGF0dXMSIgoMZG93bmxvYWRhYmxlGA'
    'YgASgIUgxkb3dubG9hZGFibGU=');

@$core.Deprecated('Use ticketCommentDescriptor instead')
const TicketComment$json = {
  '1': 'TicketComment',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'author_name', '3': 2, '4': 1, '5': 9, '10': 'authorName'},
    {'1': 'body', '3': 3, '4': 1, '5': 9, '10': 'body'},
    {'1': 'mine', '3': 4, '4': 1, '5': 8, '10': 'mine'},
    {
      '1': 'attachments',
      '3': 5,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.AttachmentInfo',
      '10': 'attachments'
    },
    {
      '1': 'created_at',
      '3': 6,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'createdAt'
    },
  ],
};

/// Descriptor for `TicketComment`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List ticketCommentDescriptor = $convert.base64Decode(
    'Cg1UaWNrZXRDb21tZW50Eg4KAmlkGAEgASgJUgJpZBIfCgthdXRob3JfbmFtZRgCIAEoCVIKYX'
    'V0aG9yTmFtZRISCgRib2R5GAMgASgJUgRib2R5EhIKBG1pbmUYBCABKAhSBG1pbmUSQgoLYXR0'
    'YWNobWVudHMYBSADKAsyIC5tb2JpbGVnYXRld2F5LnYxLkF0dGFjaG1lbnRJbmZvUgthdHRhY2'
    'htZW50cxI5CgpjcmVhdGVkX2F0GAYgASgLMhouZ29vZ2xlLnByb3RvYnVmLlRpbWVzdGFtcFIJ'
    'Y3JlYXRlZEF0');

@$core.Deprecated('Use slaInfoDescriptor instead')
const SlaInfo$json = {
  '1': 'SlaInfo',
  '2': [
    {
      '1': 'response_due',
      '3': 1,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'responseDue'
    },
    {
      '1': 'resolution_due',
      '3': 2,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'resolutionDue'
    },
    {'1': 'paused', '3': 3, '4': 1, '5': 8, '10': 'paused'},
    {
      '1': 'response_breached',
      '3': 4,
      '4': 1,
      '5': 8,
      '10': 'responseBreached'
    },
    {
      '1': 'resolution_breached',
      '3': 5,
      '4': 1,
      '5': 8,
      '10': 'resolutionBreached'
    },
    {
      '1': 'resolution_remaining_minutes',
      '3': 6,
      '4': 1,
      '5': 3,
      '10': 'resolutionRemainingMinutes'
    },
  ],
};

/// Descriptor for `SlaInfo`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List slaInfoDescriptor = $convert.base64Decode(
    'CgdTbGFJbmZvEj0KDHJlc3BvbnNlX2R1ZRgBIAEoCzIaLmdvb2dsZS5wcm90b2J1Zi5UaW1lc3'
    'RhbXBSC3Jlc3BvbnNlRHVlEkEKDnJlc29sdXRpb25fZHVlGAIgASgLMhouZ29vZ2xlLnByb3Rv'
    'YnVmLlRpbWVzdGFtcFINcmVzb2x1dGlvbkR1ZRIWCgZwYXVzZWQYAyABKAhSBnBhdXNlZBIrCh'
    'FyZXNwb25zZV9icmVhY2hlZBgEIAEoCFIQcmVzcG9uc2VCcmVhY2hlZBIvChNyZXNvbHV0aW9u'
    'X2JyZWFjaGVkGAUgASgIUhJyZXNvbHV0aW9uQnJlYWNoZWQSQAoccmVzb2x1dGlvbl9yZW1haW'
    '5pbmdfbWludXRlcxgGIAEoA1IacmVzb2x1dGlvblJlbWFpbmluZ01pbnV0ZXM=');

@$core.Deprecated('Use assetCardDescriptor instead')
const AssetCard$json = {
  '1': 'AssetCard',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'tag', '3': 2, '4': 1, '5': 9, '10': 'tag'},
    {'1': 'kind', '3': 3, '4': 1, '5': 9, '10': 'kind'},
    {'1': 'model', '3': 4, '4': 1, '5': 9, '10': 'model'},
    {'1': 'status', '3': 5, '4': 1, '5': 9, '10': 'status'},
    {'1': 'location', '3': 6, '4': 1, '5': 9, '10': 'location'},
    {
      '1': 'warranty_end',
      '3': 7,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'warrantyEnd'
    },
  ],
};

/// Descriptor for `AssetCard`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List assetCardDescriptor = $convert.base64Decode(
    'CglBc3NldENhcmQSDgoCaWQYASABKAlSAmlkEhAKA3RhZxgCIAEoCVIDdGFnEhIKBGtpbmQYAy'
    'ABKAlSBGtpbmQSFAoFbW9kZWwYBCABKAlSBW1vZGVsEhYKBnN0YXR1cxgFIAEoCVIGc3RhdHVz'
    'EhoKCGxvY2F0aW9uGAYgASgJUghsb2NhdGlvbhI9Cgx3YXJyYW50eV9lbmQYByABKAsyGi5nb2'
    '9nbGUucHJvdG9idWYuVGltZXN0YW1wUgt3YXJyYW50eUVuZA==');

@$core.Deprecated('Use inboxItemDescriptor instead')
const InboxItem$json = {
  '1': 'InboxItem',
  '2': [
    {'1': 'id', '3': 1, '4': 1, '5': 9, '10': 'id'},
    {'1': 'kind', '3': 2, '4': 1, '5': 9, '10': 'kind'},
    {'1': 'title', '3': 3, '4': 1, '5': 9, '10': 'title'},
    {'1': 'body', '3': 4, '4': 1, '5': 9, '10': 'body'},
    {'1': 'ticket_id', '3': 5, '4': 1, '5': 9, '10': 'ticketId'},
    {'1': 'asset_id', '3': 6, '4': 1, '5': 9, '10': 'assetId'},
    {'1': 'read', '3': 7, '4': 1, '5': 8, '10': 'read'},
    {
      '1': 'created_at',
      '3': 8,
      '4': 1,
      '5': 11,
      '6': '.google.protobuf.Timestamp',
      '10': 'createdAt'
    },
  ],
};

/// Descriptor for `InboxItem`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List inboxItemDescriptor = $convert.base64Decode(
    'CglJbmJveEl0ZW0SDgoCaWQYASABKAlSAmlkEhIKBGtpbmQYAiABKAlSBGtpbmQSFAoFdGl0bG'
    'UYAyABKAlSBXRpdGxlEhIKBGJvZHkYBCABKAlSBGJvZHkSGwoJdGlja2V0X2lkGAUgASgJUgh0'
    'aWNrZXRJZBIZCghhc3NldF9pZBgGIAEoCVIHYXNzZXRJZBISCgRyZWFkGAcgASgIUgRyZWFkEj'
    'kKCmNyZWF0ZWRfYXQYCCABKAsyGi5nb29nbGUucHJvdG9idWYuVGltZXN0YW1wUgljcmVhdGVk'
    'QXQ=');

@$core.Deprecated('Use channelPreferenceDescriptor instead')
const ChannelPreference$json = {
  '1': 'ChannelPreference',
  '2': [
    {'1': 'kind', '3': 1, '4': 1, '5': 9, '10': 'kind'},
    {'1': 'push', '3': 2, '4': 1, '5': 8, '10': 'push'},
    {'1': 'sms', '3': 3, '4': 1, '5': 8, '10': 'sms'},
    {'1': 'in_app', '3': 4, '4': 1, '5': 8, '10': 'inApp'},
  ],
};

/// Descriptor for `ChannelPreference`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List channelPreferenceDescriptor = $convert.base64Decode(
    'ChFDaGFubmVsUHJlZmVyZW5jZRISCgRraW5kGAEgASgJUgRraW5kEhIKBHB1c2gYAiABKAhSBH'
    'B1c2gSEAoDc21zGAMgASgIUgNzbXMSFQoGaW5fYXBwGAQgASgIUgVpbkFwcA==');

@$core.Deprecated('Use settingsDescriptor instead')
const Settings$json = {
  '1': 'Settings',
  '2': [
    {
      '1': 'channels',
      '3': 1,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.ChannelPreference',
      '10': 'channels'
    },
    {'1': 'locale', '3': 2, '4': 1, '5': 9, '10': 'locale'},
    {'1': 'time_zone', '3': 3, '4': 1, '5': 9, '10': 'timeZone'},
  ],
};

/// Descriptor for `Settings`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List settingsDescriptor = $convert.base64Decode(
    'CghTZXR0aW5ncxI/CghjaGFubmVscxgBIAMoCzIjLm1vYmlsZWdhdGV3YXkudjEuQ2hhbm5lbF'
    'ByZWZlcmVuY2VSCGNoYW5uZWxzEhYKBmxvY2FsZRgCIAEoCVIGbG9jYWxlEhsKCXRpbWVfem9u'
    'ZRgDIAEoCVIIdGltZVpvbmU=');

@$core.Deprecated('Use getHomeRequestDescriptor instead')
const GetHomeRequest$json = {
  '1': 'GetHomeRequest',
};

/// Descriptor for `GetHomeRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getHomeRequestDescriptor =
    $convert.base64Decode('Cg5HZXRIb21lUmVxdWVzdA==');

@$core.Deprecated('Use getHomeResponseDescriptor instead')
const GetHomeResponse$json = {
  '1': 'GetHomeResponse',
  '2': [
    {'1': 'display_name', '3': 1, '4': 1, '5': 9, '10': 'displayName'},
    {
      '1': 'open_tickets',
      '3': 2,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.TicketSummary',
      '10': 'openTickets'
    },
    {'1': 'unread_count', '3': 3, '4': 1, '5': 5, '10': 'unreadCount'},
    {'1': 'asset_count', '3': 4, '4': 1, '5': 5, '10': 'assetCount'},
    {
      '1': 'newest_articles',
      '3': 5,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.ArticleSummary',
      '10': 'newestArticles'
    },
  ],
};

/// Descriptor for `GetHomeResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getHomeResponseDescriptor = $convert.base64Decode(
    'Cg9HZXRIb21lUmVzcG9uc2USIQoMZGlzcGxheV9uYW1lGAEgASgJUgtkaXNwbGF5TmFtZRJCCg'
    'xvcGVuX3RpY2tldHMYAiADKAsyHy5tb2JpbGVnYXRld2F5LnYxLlRpY2tldFN1bW1hcnlSC29w'
    'ZW5UaWNrZXRzEiEKDHVucmVhZF9jb3VudBgDIAEoBVILdW5yZWFkQ291bnQSHwoLYXNzZXRfY2'
    '91bnQYBCABKAVSCmFzc2V0Q291bnQSSQoPbmV3ZXN0X2FydGljbGVzGAUgAygLMiAubW9iaWxl'
    'Z2F0ZXdheS52MS5BcnRpY2xlU3VtbWFyeVIObmV3ZXN0QXJ0aWNsZXM=');

@$core.Deprecated('Use listMyTicketsRequestDescriptor instead')
const ListMyTicketsRequest$json = {
  '1': 'ListMyTicketsRequest',
  '2': [
    {'1': 'page_size', '3': 1, '4': 1, '5': 5, '10': 'pageSize'},
    {'1': 'page_token', '3': 2, '4': 1, '5': 9, '10': 'pageToken'},
  ],
};

/// Descriptor for `ListMyTicketsRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List listMyTicketsRequestDescriptor = $convert.base64Decode(
    'ChRMaXN0TXlUaWNrZXRzUmVxdWVzdBIbCglwYWdlX3NpemUYASABKAVSCHBhZ2VTaXplEh0KCn'
    'BhZ2VfdG9rZW4YAiABKAlSCXBhZ2VUb2tlbg==');

@$core.Deprecated('Use listMyTicketsResponseDescriptor instead')
const ListMyTicketsResponse$json = {
  '1': 'ListMyTicketsResponse',
  '2': [
    {
      '1': 'tickets',
      '3': 1,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.TicketSummary',
      '10': 'tickets'
    },
    {'1': 'next_page_token', '3': 2, '4': 1, '5': 9, '10': 'nextPageToken'},
  ],
};

/// Descriptor for `ListMyTicketsResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List listMyTicketsResponseDescriptor = $convert.base64Decode(
    'ChVMaXN0TXlUaWNrZXRzUmVzcG9uc2USOQoHdGlja2V0cxgBIAMoCzIfLm1vYmlsZWdhdGV3YX'
    'kudjEuVGlja2V0U3VtbWFyeVIHdGlja2V0cxImCg9uZXh0X3BhZ2VfdG9rZW4YAiABKAlSDW5l'
    'eHRQYWdlVG9rZW4=');

@$core.Deprecated('Use getTicketDetailRequestDescriptor instead')
const GetTicketDetailRequest$json = {
  '1': 'GetTicketDetailRequest',
  '2': [
    {'1': 'ticket_id', '3': 1, '4': 1, '5': 9, '10': 'ticketId'},
  ],
};

/// Descriptor for `GetTicketDetailRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getTicketDetailRequestDescriptor =
    $convert.base64Decode(
        'ChZHZXRUaWNrZXREZXRhaWxSZXF1ZXN0EhsKCXRpY2tldF9pZBgBIAEoCVIIdGlja2V0SWQ=');

@$core.Deprecated('Use getTicketDetailResponseDescriptor instead')
const GetTicketDetailResponse$json = {
  '1': 'GetTicketDetailResponse',
  '2': [
    {
      '1': 'ticket',
      '3': 1,
      '4': 1,
      '5': 11,
      '6': '.mobilegateway.v1.TicketSummary',
      '10': 'ticket'
    },
    {'1': 'description', '3': 2, '4': 1, '5': 9, '10': 'description'},
    {'1': 'assignee_name', '3': 3, '4': 1, '5': 9, '10': 'assigneeName'},
    {
      '1': 'comments',
      '3': 4,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.TicketComment',
      '10': 'comments'
    },
    {
      '1': 'attachments',
      '3': 5,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.AttachmentInfo',
      '10': 'attachments'
    },
    {
      '1': 'sla',
      '3': 6,
      '4': 1,
      '5': 11,
      '6': '.mobilegateway.v1.SlaInfo',
      '10': 'sla'
    },
    {
      '1': 'assets',
      '3': 7,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.AssetCard',
      '10': 'assets'
    },
    {'1': 'can_comment', '3': 8, '4': 1, '5': 8, '10': 'canComment'},
    {'1': 'can_reopen', '3': 9, '4': 1, '5': 8, '10': 'canReopen'},
  ],
};

/// Descriptor for `GetTicketDetailResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getTicketDetailResponseDescriptor = $convert.base64Decode(
    'ChdHZXRUaWNrZXREZXRhaWxSZXNwb25zZRI3CgZ0aWNrZXQYASABKAsyHy5tb2JpbGVnYXRld2'
    'F5LnYxLlRpY2tldFN1bW1hcnlSBnRpY2tldBIgCgtkZXNjcmlwdGlvbhgCIAEoCVILZGVzY3Jp'
    'cHRpb24SIwoNYXNzaWduZWVfbmFtZRgDIAEoCVIMYXNzaWduZWVOYW1lEjsKCGNvbW1lbnRzGA'
    'QgAygLMh8ubW9iaWxlZ2F0ZXdheS52MS5UaWNrZXRDb21tZW50Ughjb21tZW50cxJCCgthdHRh'
    'Y2htZW50cxgFIAMoCzIgLm1vYmlsZWdhdGV3YXkudjEuQXR0YWNobWVudEluZm9SC2F0dGFjaG'
    '1lbnRzEisKA3NsYRgGIAEoCzIZLm1vYmlsZWdhdGV3YXkudjEuU2xhSW5mb1IDc2xhEjMKBmFz'
    'c2V0cxgHIAMoCzIbLm1vYmlsZWdhdGV3YXkudjEuQXNzZXRDYXJkUgZhc3NldHMSHwoLY2FuX2'
    'NvbW1lbnQYCCABKAhSCmNhbkNvbW1lbnQSHQoKY2FuX3Jlb3BlbhgJIAEoCFIJY2FuUmVvcGVu');

@$core.Deprecated('Use createTicketRequestDescriptor instead')
const CreateTicketRequest$json = {
  '1': 'CreateTicketRequest',
  '2': [
    {'1': 'title', '3': 1, '4': 1, '5': 9, '10': 'title'},
    {'1': 'description', '3': 2, '4': 1, '5': 9, '10': 'description'},
    {'1': 'category', '3': 3, '4': 1, '5': 9, '10': 'category'},
    {'1': 'priority', '3': 4, '4': 1, '5': 9, '10': 'priority'},
    {'1': 'asset_ids', '3': 5, '4': 3, '5': 9, '10': 'assetIds'},
    {'1': 'attachment_ids', '3': 6, '4': 3, '5': 9, '10': 'attachmentIds'},
  ],
};

/// Descriptor for `CreateTicketRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List createTicketRequestDescriptor = $convert.base64Decode(
    'ChNDcmVhdGVUaWNrZXRSZXF1ZXN0EhQKBXRpdGxlGAEgASgJUgV0aXRsZRIgCgtkZXNjcmlwdG'
    'lvbhgCIAEoCVILZGVzY3JpcHRpb24SGgoIY2F0ZWdvcnkYAyABKAlSCGNhdGVnb3J5EhoKCHBy'
    'aW9yaXR5GAQgASgJUghwcmlvcml0eRIbCglhc3NldF9pZHMYBSADKAlSCGFzc2V0SWRzEiUKDm'
    'F0dGFjaG1lbnRfaWRzGAYgAygJUg1hdHRhY2htZW50SWRz');

@$core.Deprecated('Use createTicketResponseDescriptor instead')
const CreateTicketResponse$json = {
  '1': 'CreateTicketResponse',
  '2': [
    {
      '1': 'ticket',
      '3': 1,
      '4': 1,
      '5': 11,
      '6': '.mobilegateway.v1.TicketSummary',
      '10': 'ticket'
    },
    {
      '1': 'suggestions',
      '3': 2,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.ArticleSummary',
      '10': 'suggestions'
    },
  ],
};

/// Descriptor for `CreateTicketResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List createTicketResponseDescriptor = $convert.base64Decode(
    'ChRDcmVhdGVUaWNrZXRSZXNwb25zZRI3CgZ0aWNrZXQYASABKAsyHy5tb2JpbGVnYXRld2F5Ln'
    'YxLlRpY2tldFN1bW1hcnlSBnRpY2tldBJCCgtzdWdnZXN0aW9ucxgCIAMoCzIgLm1vYmlsZWdh'
    'dGV3YXkudjEuQXJ0aWNsZVN1bW1hcnlSC3N1Z2dlc3Rpb25z');

@$core.Deprecated('Use suggestArticlesRequestDescriptor instead')
const SuggestArticlesRequest$json = {
  '1': 'SuggestArticlesRequest',
  '2': [
    {'1': 'title', '3': 1, '4': 1, '5': 9, '10': 'title'},
    {'1': 'category', '3': 2, '4': 1, '5': 9, '10': 'category'},
  ],
};

/// Descriptor for `SuggestArticlesRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List suggestArticlesRequestDescriptor =
    $convert.base64Decode(
        'ChZTdWdnZXN0QXJ0aWNsZXNSZXF1ZXN0EhQKBXRpdGxlGAEgASgJUgV0aXRsZRIaCghjYXRlZ2'
        '9yeRgCIAEoCVIIY2F0ZWdvcnk=');

@$core.Deprecated('Use suggestArticlesResponseDescriptor instead')
const SuggestArticlesResponse$json = {
  '1': 'SuggestArticlesResponse',
  '2': [
    {
      '1': 'articles',
      '3': 1,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.ArticleSummary',
      '10': 'articles'
    },
  ],
};

/// Descriptor for `SuggestArticlesResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List suggestArticlesResponseDescriptor =
    $convert.base64Decode(
        'ChdTdWdnZXN0QXJ0aWNsZXNSZXNwb25zZRI8CghhcnRpY2xlcxgBIAMoCzIgLm1vYmlsZWdhdG'
        'V3YXkudjEuQXJ0aWNsZVN1bW1hcnlSCGFydGljbGVz');

@$core.Deprecated('Use addCommentRequestDescriptor instead')
const AddCommentRequest$json = {
  '1': 'AddCommentRequest',
  '2': [
    {'1': 'ticket_id', '3': 1, '4': 1, '5': 9, '10': 'ticketId'},
    {'1': 'body', '3': 2, '4': 1, '5': 9, '10': 'body'},
    {'1': 'attachment_ids', '3': 3, '4': 3, '5': 9, '10': 'attachmentIds'},
  ],
};

/// Descriptor for `AddCommentRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List addCommentRequestDescriptor = $convert.base64Decode(
    'ChFBZGRDb21tZW50UmVxdWVzdBIbCgl0aWNrZXRfaWQYASABKAlSCHRpY2tldElkEhIKBGJvZH'
    'kYAiABKAlSBGJvZHkSJQoOYXR0YWNobWVudF9pZHMYAyADKAlSDWF0dGFjaG1lbnRJZHM=');

@$core.Deprecated('Use reopenTicketRequestDescriptor instead')
const ReopenTicketRequest$json = {
  '1': 'ReopenTicketRequest',
  '2': [
    {'1': 'ticket_id', '3': 1, '4': 1, '5': 9, '10': 'ticketId'},
  ],
};

/// Descriptor for `ReopenTicketRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List reopenTicketRequestDescriptor =
    $convert.base64Decode(
        'ChNSZW9wZW5UaWNrZXRSZXF1ZXN0EhsKCXRpY2tldF9pZBgBIAEoCVIIdGlja2V0SWQ=');

@$core.Deprecated('Use startAttachmentUploadRequestDescriptor instead')
const StartAttachmentUploadRequest$json = {
  '1': 'StartAttachmentUploadRequest',
  '2': [
    {'1': 'ticket_id', '3': 1, '4': 1, '5': 9, '10': 'ticketId'},
    {'1': 'file_name', '3': 2, '4': 1, '5': 9, '10': 'fileName'},
    {'1': 'content_type', '3': 3, '4': 1, '5': 9, '10': 'contentType'},
    {'1': 'size', '3': 4, '4': 1, '5': 3, '10': 'size'},
  ],
};

/// Descriptor for `StartAttachmentUploadRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List startAttachmentUploadRequestDescriptor =
    $convert.base64Decode(
        'ChxTdGFydEF0dGFjaG1lbnRVcGxvYWRSZXF1ZXN0EhsKCXRpY2tldF9pZBgBIAEoCVIIdGlja2'
        'V0SWQSGwoJZmlsZV9uYW1lGAIgASgJUghmaWxlTmFtZRIhCgxjb250ZW50X3R5cGUYAyABKAlS'
        'C2NvbnRlbnRUeXBlEhIKBHNpemUYBCABKANSBHNpemU=');

@$core.Deprecated('Use startAttachmentUploadResponseDescriptor instead')
const StartAttachmentUploadResponse$json = {
  '1': 'StartAttachmentUploadResponse',
  '2': [
    {
      '1': 'attachment',
      '3': 1,
      '4': 1,
      '5': 11,
      '6': '.mobilegateway.v1.AttachmentInfo',
      '10': 'attachment'
    },
    {'1': 'upload_url', '3': 2, '4': 1, '5': 9, '10': 'uploadUrl'},
  ],
};

/// Descriptor for `StartAttachmentUploadResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List startAttachmentUploadResponseDescriptor =
    $convert.base64Decode(
        'Ch1TdGFydEF0dGFjaG1lbnRVcGxvYWRSZXNwb25zZRJACgphdHRhY2htZW50GAEgASgLMiAubW'
        '9iaWxlZ2F0ZXdheS52MS5BdHRhY2htZW50SW5mb1IKYXR0YWNobWVudBIdCgp1cGxvYWRfdXJs'
        'GAIgASgJUgl1cGxvYWRVcmw=');

@$core.Deprecated('Use completeAttachmentUploadRequestDescriptor instead')
const CompleteAttachmentUploadRequest$json = {
  '1': 'CompleteAttachmentUploadRequest',
  '2': [
    {'1': 'attachment_id', '3': 1, '4': 1, '5': 9, '10': 'attachmentId'},
  ],
};

/// Descriptor for `CompleteAttachmentUploadRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List completeAttachmentUploadRequestDescriptor =
    $convert.base64Decode(
        'Ch9Db21wbGV0ZUF0dGFjaG1lbnRVcGxvYWRSZXF1ZXN0EiMKDWF0dGFjaG1lbnRfaWQYASABKA'
        'lSDGF0dGFjaG1lbnRJZA==');

@$core.Deprecated('Use getAttachmentUrlRequestDescriptor instead')
const GetAttachmentUrlRequest$json = {
  '1': 'GetAttachmentUrlRequest',
  '2': [
    {'1': 'attachment_id', '3': 1, '4': 1, '5': 9, '10': 'attachmentId'},
  ],
};

/// Descriptor for `GetAttachmentUrlRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getAttachmentUrlRequestDescriptor =
    $convert.base64Decode(
        'ChdHZXRBdHRhY2htZW50VXJsUmVxdWVzdBIjCg1hdHRhY2htZW50X2lkGAEgASgJUgxhdHRhY2'
        'htZW50SWQ=');

@$core.Deprecated('Use getAttachmentUrlResponseDescriptor instead')
const GetAttachmentUrlResponse$json = {
  '1': 'GetAttachmentUrlResponse',
  '2': [
    {'1': 'url', '3': 1, '4': 1, '5': 9, '10': 'url'},
  ],
};

/// Descriptor for `GetAttachmentUrlResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getAttachmentUrlResponseDescriptor =
    $convert.base64Decode(
        'ChhHZXRBdHRhY2htZW50VXJsUmVzcG9uc2USEAoDdXJsGAEgASgJUgN1cmw=');

@$core.Deprecated('Use searchKnowledgeRequestDescriptor instead')
const SearchKnowledgeRequest$json = {
  '1': 'SearchKnowledgeRequest',
  '2': [
    {'1': 'query', '3': 1, '4': 1, '5': 9, '10': 'query'},
    {'1': 'page_size', '3': 2, '4': 1, '5': 5, '10': 'pageSize'},
    {'1': 'page_token', '3': 3, '4': 1, '5': 9, '10': 'pageToken'},
  ],
};

/// Descriptor for `SearchKnowledgeRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List searchKnowledgeRequestDescriptor = $convert.base64Decode(
    'ChZTZWFyY2hLbm93bGVkZ2VSZXF1ZXN0EhQKBXF1ZXJ5GAEgASgJUgVxdWVyeRIbCglwYWdlX3'
    'NpemUYAiABKAVSCHBhZ2VTaXplEh0KCnBhZ2VfdG9rZW4YAyABKAlSCXBhZ2VUb2tlbg==');

@$core.Deprecated('Use searchKnowledgeResponseDescriptor instead')
const SearchKnowledgeResponse$json = {
  '1': 'SearchKnowledgeResponse',
  '2': [
    {
      '1': 'articles',
      '3': 1,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.ArticleSummary',
      '10': 'articles'
    },
    {'1': 'next_page_token', '3': 2, '4': 1, '5': 9, '10': 'nextPageToken'},
  ],
};

/// Descriptor for `SearchKnowledgeResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List searchKnowledgeResponseDescriptor = $convert.base64Decode(
    'ChdTZWFyY2hLbm93bGVkZ2VSZXNwb25zZRI8CghhcnRpY2xlcxgBIAMoCzIgLm1vYmlsZWdhdG'
    'V3YXkudjEuQXJ0aWNsZVN1bW1hcnlSCGFydGljbGVzEiYKD25leHRfcGFnZV90b2tlbhgCIAEo'
    'CVINbmV4dFBhZ2VUb2tlbg==');

@$core.Deprecated('Use getArticleRequestDescriptor instead')
const GetArticleRequest$json = {
  '1': 'GetArticleRequest',
  '2': [
    {'1': 'article_id', '3': 1, '4': 1, '5': 9, '10': 'articleId'},
  ],
};

/// Descriptor for `GetArticleRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getArticleRequestDescriptor = $convert.base64Decode(
    'ChFHZXRBcnRpY2xlUmVxdWVzdBIdCgphcnRpY2xlX2lkGAEgASgJUglhcnRpY2xlSWQ=');

@$core.Deprecated('Use rateArticleRequestDescriptor instead')
const RateArticleRequest$json = {
  '1': 'RateArticleRequest',
  '2': [
    {'1': 'article_id', '3': 1, '4': 1, '5': 9, '10': 'articleId'},
    {'1': 'helpful', '3': 2, '4': 1, '5': 8, '10': 'helpful'},
  ],
};

/// Descriptor for `RateArticleRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List rateArticleRequestDescriptor = $convert.base64Decode(
    'ChJSYXRlQXJ0aWNsZVJlcXVlc3QSHQoKYXJ0aWNsZV9pZBgBIAEoCVIJYXJ0aWNsZUlkEhgKB2'
    'hlbHBmdWwYAiABKAhSB2hlbHBmdWw=');

@$core.Deprecated('Use listMyAssetsRequestDescriptor instead')
const ListMyAssetsRequest$json = {
  '1': 'ListMyAssetsRequest',
};

/// Descriptor for `ListMyAssetsRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List listMyAssetsRequestDescriptor =
    $convert.base64Decode('ChNMaXN0TXlBc3NldHNSZXF1ZXN0');

@$core.Deprecated('Use listMyAssetsResponseDescriptor instead')
const ListMyAssetsResponse$json = {
  '1': 'ListMyAssetsResponse',
  '2': [
    {
      '1': 'assets',
      '3': 1,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.AssetCard',
      '10': 'assets'
    },
  ],
};

/// Descriptor for `ListMyAssetsResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List listMyAssetsResponseDescriptor = $convert.base64Decode(
    'ChRMaXN0TXlBc3NldHNSZXNwb25zZRIzCgZhc3NldHMYASADKAsyGy5tb2JpbGVnYXRld2F5Ln'
    'YxLkFzc2V0Q2FyZFIGYXNzZXRz');

@$core.Deprecated('Use getAssetRequestDescriptor instead')
const GetAssetRequest$json = {
  '1': 'GetAssetRequest',
  '2': [
    {'1': 'asset_id', '3': 1, '4': 1, '5': 9, '10': 'assetId'},
  ],
};

/// Descriptor for `GetAssetRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getAssetRequestDescriptor = $convert.base64Decode(
    'Cg9HZXRBc3NldFJlcXVlc3QSGQoIYXNzZXRfaWQYASABKAlSB2Fzc2V0SWQ=');

@$core.Deprecated('Use reportAssetProblemRequestDescriptor instead')
const ReportAssetProblemRequest$json = {
  '1': 'ReportAssetProblemRequest',
  '2': [
    {'1': 'asset_id', '3': 1, '4': 1, '5': 9, '10': 'assetId'},
    {'1': 'title', '3': 2, '4': 1, '5': 9, '10': 'title'},
    {'1': 'description', '3': 3, '4': 1, '5': 9, '10': 'description'},
  ],
};

/// Descriptor for `ReportAssetProblemRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List reportAssetProblemRequestDescriptor = $convert.base64Decode(
    'ChlSZXBvcnRBc3NldFByb2JsZW1SZXF1ZXN0EhkKCGFzc2V0X2lkGAEgASgJUgdhc3NldElkEh'
    'QKBXRpdGxlGAIgASgJUgV0aXRsZRIgCgtkZXNjcmlwdGlvbhgDIAEoCVILZGVzY3JpcHRpb24=');

@$core.Deprecated('Use listNotificationsRequestDescriptor instead')
const ListNotificationsRequest$json = {
  '1': 'ListNotificationsRequest',
  '2': [
    {'1': 'page_size', '3': 1, '4': 1, '5': 5, '10': 'pageSize'},
    {'1': 'page_token', '3': 2, '4': 1, '5': 9, '10': 'pageToken'},
    {'1': 'unread_only', '3': 3, '4': 1, '5': 8, '10': 'unreadOnly'},
  ],
};

/// Descriptor for `ListNotificationsRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List listNotificationsRequestDescriptor = $convert.base64Decode(
    'ChhMaXN0Tm90aWZpY2F0aW9uc1JlcXVlc3QSGwoJcGFnZV9zaXplGAEgASgFUghwYWdlU2l6ZR'
    'IdCgpwYWdlX3Rva2VuGAIgASgJUglwYWdlVG9rZW4SHwoLdW5yZWFkX29ubHkYAyABKAhSCnVu'
    'cmVhZE9ubHk=');

@$core.Deprecated('Use listNotificationsResponseDescriptor instead')
const ListNotificationsResponse$json = {
  '1': 'ListNotificationsResponse',
  '2': [
    {
      '1': 'items',
      '3': 1,
      '4': 3,
      '5': 11,
      '6': '.mobilegateway.v1.InboxItem',
      '10': 'items'
    },
    {'1': 'next_page_token', '3': 2, '4': 1, '5': 9, '10': 'nextPageToken'},
    {'1': 'unread_count', '3': 3, '4': 1, '5': 5, '10': 'unreadCount'},
  ],
};

/// Descriptor for `ListNotificationsResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List listNotificationsResponseDescriptor = $convert.base64Decode(
    'ChlMaXN0Tm90aWZpY2F0aW9uc1Jlc3BvbnNlEjEKBWl0ZW1zGAEgAygLMhsubW9iaWxlZ2F0ZX'
    'dheS52MS5JbmJveEl0ZW1SBWl0ZW1zEiYKD25leHRfcGFnZV90b2tlbhgCIAEoCVINbmV4dFBh'
    'Z2VUb2tlbhIhCgx1bnJlYWRfY291bnQYAyABKAVSC3VucmVhZENvdW50');

@$core.Deprecated('Use markReadRequestDescriptor instead')
const MarkReadRequest$json = {
  '1': 'MarkReadRequest',
  '2': [
    {'1': 'ids', '3': 1, '4': 3, '5': 9, '10': 'ids'},
  ],
};

/// Descriptor for `MarkReadRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List markReadRequestDescriptor =
    $convert.base64Decode('Cg9NYXJrUmVhZFJlcXVlc3QSEAoDaWRzGAEgAygJUgNpZHM=');

@$core.Deprecated('Use markReadResponseDescriptor instead')
const MarkReadResponse$json = {
  '1': 'MarkReadResponse',
  '2': [
    {'1': 'marked', '3': 1, '4': 1, '5': 5, '10': 'marked'},
  ],
};

/// Descriptor for `MarkReadResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List markReadResponseDescriptor = $convert
    .base64Decode('ChBNYXJrUmVhZFJlc3BvbnNlEhYKBm1hcmtlZBgBIAEoBVIGbWFya2Vk');

@$core.Deprecated('Use markAllReadRequestDescriptor instead')
const MarkAllReadRequest$json = {
  '1': 'MarkAllReadRequest',
};

/// Descriptor for `MarkAllReadRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List markAllReadRequestDescriptor =
    $convert.base64Decode('ChJNYXJrQWxsUmVhZFJlcXVlc3Q=');

@$core.Deprecated('Use registerDeviceRequestDescriptor instead')
const RegisterDeviceRequest$json = {
  '1': 'RegisterDeviceRequest',
  '2': [
    {'1': 'platform', '3': 1, '4': 1, '5': 9, '10': 'platform'},
    {'1': 'push_token', '3': 2, '4': 1, '5': 9, '10': 'pushToken'},
    {'1': 'app_version', '3': 3, '4': 1, '5': 9, '10': 'appVersion'},
  ],
};

/// Descriptor for `RegisterDeviceRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List registerDeviceRequestDescriptor = $convert.base64Decode(
    'ChVSZWdpc3RlckRldmljZVJlcXVlc3QSGgoIcGxhdGZvcm0YASABKAlSCHBsYXRmb3JtEh0KCn'
    'B1c2hfdG9rZW4YAiABKAlSCXB1c2hUb2tlbhIfCgthcHBfdmVyc2lvbhgDIAEoCVIKYXBwVmVy'
    'c2lvbg==');

@$core.Deprecated('Use registerDeviceResponseDescriptor instead')
const RegisterDeviceResponse$json = {
  '1': 'RegisterDeviceResponse',
};

/// Descriptor for `RegisterDeviceResponse`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List registerDeviceResponseDescriptor =
    $convert.base64Decode('ChZSZWdpc3RlckRldmljZVJlc3BvbnNl');

@$core.Deprecated('Use getPreferencesRequestDescriptor instead')
const GetPreferencesRequest$json = {
  '1': 'GetPreferencesRequest',
};

/// Descriptor for `GetPreferencesRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List getPreferencesRequestDescriptor =
    $convert.base64Decode('ChVHZXRQcmVmZXJlbmNlc1JlcXVlc3Q=');

@$core.Deprecated('Use setPreferencesRequestDescriptor instead')
const SetPreferencesRequest$json = {
  '1': 'SetPreferencesRequest',
  '2': [
    {
      '1': 'settings',
      '3': 1,
      '4': 1,
      '5': 11,
      '6': '.mobilegateway.v1.Settings',
      '10': 'settings'
    },
  ],
};

/// Descriptor for `SetPreferencesRequest`. Decode as a `google.protobuf.DescriptorProto`.
final $typed_data.Uint8List setPreferencesRequestDescriptor = $convert.base64Decode(
    'ChVTZXRQcmVmZXJlbmNlc1JlcXVlc3QSNgoIc2V0dGluZ3MYASABKAsyGi5tb2JpbGVnYXRld2'
    'F5LnYxLlNldHRpbmdzUghzZXR0aW5ncw==');

const $core.Map<$core.String, $core.dynamic> MobileGatewayServiceBase$json = {
  '1': 'MobileGatewayService',
  '2': [
    {
      '1': 'GetHome',
      '2': '.mobilegateway.v1.GetHomeRequest',
      '3': '.mobilegateway.v1.GetHomeResponse',
      '4': {}
    },
    {
      '1': 'ListMyTickets',
      '2': '.mobilegateway.v1.ListMyTicketsRequest',
      '3': '.mobilegateway.v1.ListMyTicketsResponse',
      '4': {}
    },
    {
      '1': 'GetTicketDetail',
      '2': '.mobilegateway.v1.GetTicketDetailRequest',
      '3': '.mobilegateway.v1.GetTicketDetailResponse',
      '4': {}
    },
    {
      '1': 'CreateTicket',
      '2': '.mobilegateway.v1.CreateTicketRequest',
      '3': '.mobilegateway.v1.CreateTicketResponse',
      '4': {}
    },
    {
      '1': 'SuggestArticles',
      '2': '.mobilegateway.v1.SuggestArticlesRequest',
      '3': '.mobilegateway.v1.SuggestArticlesResponse',
      '4': {}
    },
    {
      '1': 'AddComment',
      '2': '.mobilegateway.v1.AddCommentRequest',
      '3': '.mobilegateway.v1.TicketComment',
      '4': {}
    },
    {
      '1': 'ReopenTicket',
      '2': '.mobilegateway.v1.ReopenTicketRequest',
      '3': '.mobilegateway.v1.TicketSummary',
      '4': {}
    },
    {
      '1': 'StartAttachmentUpload',
      '2': '.mobilegateway.v1.StartAttachmentUploadRequest',
      '3': '.mobilegateway.v1.StartAttachmentUploadResponse',
      '4': {}
    },
    {
      '1': 'CompleteAttachmentUpload',
      '2': '.mobilegateway.v1.CompleteAttachmentUploadRequest',
      '3': '.mobilegateway.v1.AttachmentInfo',
      '4': {}
    },
    {
      '1': 'GetAttachmentUrl',
      '2': '.mobilegateway.v1.GetAttachmentUrlRequest',
      '3': '.mobilegateway.v1.GetAttachmentUrlResponse',
      '4': {}
    },
    {
      '1': 'SearchKnowledge',
      '2': '.mobilegateway.v1.SearchKnowledgeRequest',
      '3': '.mobilegateway.v1.SearchKnowledgeResponse',
      '4': {}
    },
    {
      '1': 'GetArticle',
      '2': '.mobilegateway.v1.GetArticleRequest',
      '3': '.mobilegateway.v1.Article',
      '4': {}
    },
    {
      '1': 'RateArticle',
      '2': '.mobilegateway.v1.RateArticleRequest',
      '3': '.mobilegateway.v1.Article',
      '4': {}
    },
    {
      '1': 'ListMyAssets',
      '2': '.mobilegateway.v1.ListMyAssetsRequest',
      '3': '.mobilegateway.v1.ListMyAssetsResponse',
      '4': {}
    },
    {
      '1': 'GetAsset',
      '2': '.mobilegateway.v1.GetAssetRequest',
      '3': '.mobilegateway.v1.AssetCard',
      '4': {}
    },
    {
      '1': 'ReportAssetProblem',
      '2': '.mobilegateway.v1.ReportAssetProblemRequest',
      '3': '.mobilegateway.v1.TicketSummary',
      '4': {}
    },
    {
      '1': 'ListNotifications',
      '2': '.mobilegateway.v1.ListNotificationsRequest',
      '3': '.mobilegateway.v1.ListNotificationsResponse',
      '4': {}
    },
    {
      '1': 'MarkRead',
      '2': '.mobilegateway.v1.MarkReadRequest',
      '3': '.mobilegateway.v1.MarkReadResponse',
      '4': {}
    },
    {
      '1': 'MarkAllRead',
      '2': '.mobilegateway.v1.MarkAllReadRequest',
      '3': '.mobilegateway.v1.MarkReadResponse',
      '4': {}
    },
    {
      '1': 'RegisterDevice',
      '2': '.mobilegateway.v1.RegisterDeviceRequest',
      '3': '.mobilegateway.v1.RegisterDeviceResponse',
      '4': {}
    },
    {
      '1': 'GetPreferences',
      '2': '.mobilegateway.v1.GetPreferencesRequest',
      '3': '.mobilegateway.v1.Settings',
      '4': {}
    },
    {
      '1': 'SetPreferences',
      '2': '.mobilegateway.v1.SetPreferencesRequest',
      '3': '.mobilegateway.v1.Settings',
      '4': {}
    },
  ],
};

@$core.Deprecated('Use mobileGatewayServiceDescriptor instead')
const $core.Map<$core.String, $core.Map<$core.String, $core.dynamic>>
    MobileGatewayServiceBase$messageJson = {
  '.mobilegateway.v1.GetHomeRequest': GetHomeRequest$json,
  '.mobilegateway.v1.GetHomeResponse': GetHomeResponse$json,
  '.mobilegateway.v1.TicketSummary': TicketSummary$json,
  '.google.protobuf.Timestamp': $0.Timestamp$json,
  '.mobilegateway.v1.ArticleSummary': ArticleSummary$json,
  '.mobilegateway.v1.ListMyTicketsRequest': ListMyTicketsRequest$json,
  '.mobilegateway.v1.ListMyTicketsResponse': ListMyTicketsResponse$json,
  '.mobilegateway.v1.GetTicketDetailRequest': GetTicketDetailRequest$json,
  '.mobilegateway.v1.GetTicketDetailResponse': GetTicketDetailResponse$json,
  '.mobilegateway.v1.TicketComment': TicketComment$json,
  '.mobilegateway.v1.AttachmentInfo': AttachmentInfo$json,
  '.mobilegateway.v1.SlaInfo': SlaInfo$json,
  '.mobilegateway.v1.AssetCard': AssetCard$json,
  '.mobilegateway.v1.CreateTicketRequest': CreateTicketRequest$json,
  '.mobilegateway.v1.CreateTicketResponse': CreateTicketResponse$json,
  '.mobilegateway.v1.SuggestArticlesRequest': SuggestArticlesRequest$json,
  '.mobilegateway.v1.SuggestArticlesResponse': SuggestArticlesResponse$json,
  '.mobilegateway.v1.AddCommentRequest': AddCommentRequest$json,
  '.mobilegateway.v1.ReopenTicketRequest': ReopenTicketRequest$json,
  '.mobilegateway.v1.StartAttachmentUploadRequest':
      StartAttachmentUploadRequest$json,
  '.mobilegateway.v1.StartAttachmentUploadResponse':
      StartAttachmentUploadResponse$json,
  '.mobilegateway.v1.CompleteAttachmentUploadRequest':
      CompleteAttachmentUploadRequest$json,
  '.mobilegateway.v1.GetAttachmentUrlRequest': GetAttachmentUrlRequest$json,
  '.mobilegateway.v1.GetAttachmentUrlResponse': GetAttachmentUrlResponse$json,
  '.mobilegateway.v1.SearchKnowledgeRequest': SearchKnowledgeRequest$json,
  '.mobilegateway.v1.SearchKnowledgeResponse': SearchKnowledgeResponse$json,
  '.mobilegateway.v1.GetArticleRequest': GetArticleRequest$json,
  '.mobilegateway.v1.Article': Article$json,
  '.mobilegateway.v1.RateArticleRequest': RateArticleRequest$json,
  '.mobilegateway.v1.ListMyAssetsRequest': ListMyAssetsRequest$json,
  '.mobilegateway.v1.ListMyAssetsResponse': ListMyAssetsResponse$json,
  '.mobilegateway.v1.GetAssetRequest': GetAssetRequest$json,
  '.mobilegateway.v1.ReportAssetProblemRequest': ReportAssetProblemRequest$json,
  '.mobilegateway.v1.ListNotificationsRequest': ListNotificationsRequest$json,
  '.mobilegateway.v1.ListNotificationsResponse': ListNotificationsResponse$json,
  '.mobilegateway.v1.InboxItem': InboxItem$json,
  '.mobilegateway.v1.MarkReadRequest': MarkReadRequest$json,
  '.mobilegateway.v1.MarkReadResponse': MarkReadResponse$json,
  '.mobilegateway.v1.MarkAllReadRequest': MarkAllReadRequest$json,
  '.mobilegateway.v1.RegisterDeviceRequest': RegisterDeviceRequest$json,
  '.mobilegateway.v1.RegisterDeviceResponse': RegisterDeviceResponse$json,
  '.mobilegateway.v1.GetPreferencesRequest': GetPreferencesRequest$json,
  '.mobilegateway.v1.Settings': Settings$json,
  '.mobilegateway.v1.ChannelPreference': ChannelPreference$json,
  '.mobilegateway.v1.SetPreferencesRequest': SetPreferencesRequest$json,
};

/// Descriptor for `MobileGatewayService`. Decode as a `google.protobuf.ServiceDescriptorProto`.
final $typed_data.Uint8List mobileGatewayServiceDescriptor = $convert.base64Decode(
    'ChRNb2JpbGVHYXRld2F5U2VydmljZRJgCgdHZXRIb21lEiAubW9iaWxlZ2F0ZXdheS52MS5HZX'
    'RIb21lUmVxdWVzdBohLm1vYmlsZWdhdGV3YXkudjEuR2V0SG9tZVJlc3BvbnNlIhCC0+STAgoS'
    'CC92MS9ob21lEnUKDUxpc3RNeVRpY2tldHMSJi5tb2JpbGVnYXRld2F5LnYxLkxpc3RNeVRpY2'
    'tldHNSZXF1ZXN0GicubW9iaWxlZ2F0ZXdheS52MS5MaXN0TXlUaWNrZXRzUmVzcG9uc2UiE4LT'
    '5JMCDRILL3YxL3RpY2tldHMShwEKD0dldFRpY2tldERldGFpbBIoLm1vYmlsZWdhdGV3YXkudj'
    'EuR2V0VGlja2V0RGV0YWlsUmVxdWVzdBopLm1vYmlsZWdhdGV3YXkudjEuR2V0VGlja2V0RGV0'
    'YWlsUmVzcG9uc2UiH4LT5JMCGRIXL3YxL3RpY2tldHMve3RpY2tldF9pZH0SdQoMQ3JlYXRlVG'
    'lja2V0EiUubW9iaWxlZ2F0ZXdheS52MS5DcmVhdGVUaWNrZXRSZXF1ZXN0GiYubW9iaWxlZ2F0'
    'ZXdheS52MS5DcmVhdGVUaWNrZXRSZXNwb25zZSIWgtPkkwIQOgEqIgsvdjEvdGlja2V0cxKEAQ'
    'oPU3VnZ2VzdEFydGljbGVzEigubW9iaWxlZ2F0ZXdheS52MS5TdWdnZXN0QXJ0aWNsZXNSZXF1'
    'ZXN0GikubW9iaWxlZ2F0ZXdheS52MS5TdWdnZXN0QXJ0aWNsZXNSZXNwb25zZSIcgtPkkwIWEh'
    'QvdjEvYXJ0aWNsZXM6c3VnZ2VzdBJ/CgpBZGRDb21tZW50EiMubW9iaWxlZ2F0ZXdheS52MS5B'
    'ZGRDb21tZW50UmVxdWVzdBofLm1vYmlsZWdhdGV3YXkudjEuVGlja2V0Q29tbWVudCIrgtPkkw'
    'IlOgEqIiAvdjEvdGlja2V0cy97dGlja2V0X2lkfS9jb21tZW50cxJ+CgxSZW9wZW5UaWNrZXQS'
    'JS5tb2JpbGVnYXRld2F5LnYxLlJlb3BlblRpY2tldFJlcXVlc3QaHy5tb2JpbGVnYXRld2F5Ln'
    'YxLlRpY2tldFN1bW1hcnkiJoLT5JMCICIeL3YxL3RpY2tldHMve3RpY2tldF9pZH06cmVvcGVu'
    'EpoBChVTdGFydEF0dGFjaG1lbnRVcGxvYWQSLi5tb2JpbGVnYXRld2F5LnYxLlN0YXJ0QXR0YW'
    'NobWVudFVwbG9hZFJlcXVlc3QaLy5tb2JpbGVnYXRld2F5LnYxLlN0YXJ0QXR0YWNobWVudFVw'
    'bG9hZFJlc3BvbnNlIiCC0+STAho6ASoiFS92MS9hdHRhY2htZW50czpzdGFydBKhAQoYQ29tcG'
    'xldGVBdHRhY2htZW50VXBsb2FkEjEubW9iaWxlZ2F0ZXdheS52MS5Db21wbGV0ZUF0dGFjaG1l'
    'bnRVcGxvYWRSZXF1ZXN0GiAubW9iaWxlZ2F0ZXdheS52MS5BdHRhY2htZW50SW5mbyIwgtPkkw'
    'IqIigvdjEvYXR0YWNobWVudHMve2F0dGFjaG1lbnRfaWR9OmNvbXBsZXRlEpYBChBHZXRBdHRh'
    'Y2htZW50VXJsEikubW9iaWxlZ2F0ZXdheS52MS5HZXRBdHRhY2htZW50VXJsUmVxdWVzdBoqLm'
    '1vYmlsZWdhdGV3YXkudjEuR2V0QXR0YWNobWVudFVybFJlc3BvbnNlIiuC0+STAiUSIy92MS9h'
    'dHRhY2htZW50cy97YXR0YWNobWVudF9pZH0vdXJsEnwKD1NlYXJjaEtub3dsZWRnZRIoLm1vYm'
    'lsZWdhdGV3YXkudjEuU2VhcmNoS25vd2xlZGdlUmVxdWVzdBopLm1vYmlsZWdhdGV3YXkudjEu'
    'U2VhcmNoS25vd2xlZGdlUmVzcG9uc2UiFILT5JMCDhIML3YxL2FydGljbGVzEm8KCkdldEFydG'
    'ljbGUSIy5tb2JpbGVnYXRld2F5LnYxLkdldEFydGljbGVSZXF1ZXN0GhkubW9iaWxlZ2F0ZXdh'
    'eS52MS5BcnRpY2xlIiGC0+STAhsSGS92MS9hcnRpY2xlcy97YXJ0aWNsZV9pZH0SeQoLUmF0ZU'
    'FydGljbGUSJC5tb2JpbGVnYXRld2F5LnYxLlJhdGVBcnRpY2xlUmVxdWVzdBoZLm1vYmlsZWdh'
    'dGV3YXkudjEuQXJ0aWNsZSIpgtPkkwIjOgEqIh4vdjEvYXJ0aWNsZXMve2FydGljbGVfaWR9On'
    'JhdGUScQoMTGlzdE15QXNzZXRzEiUubW9iaWxlZ2F0ZXdheS52MS5MaXN0TXlBc3NldHNSZXF1'
    'ZXN0GiYubW9iaWxlZ2F0ZXdheS52MS5MaXN0TXlBc3NldHNSZXNwb25zZSISgtPkkwIMEgovdj'
    'EvYXNzZXRzEmkKCEdldEFzc2V0EiEubW9iaWxlZ2F0ZXdheS52MS5HZXRBc3NldFJlcXVlc3Qa'
    'Gy5tb2JpbGVnYXRld2F5LnYxLkFzc2V0Q2FyZCIdgtPkkwIXEhUvdjEvYXNzZXRzL3thc3NldF'
    '9pZH0SkgEKElJlcG9ydEFzc2V0UHJvYmxlbRIrLm1vYmlsZWdhdGV3YXkudjEuUmVwb3J0QXNz'
    'ZXRQcm9ibGVtUmVxdWVzdBofLm1vYmlsZWdhdGV3YXkudjEuVGlja2V0U3VtbWFyeSIugtPkkw'
    'IoOgEqIiMvdjEvYXNzZXRzL3thc3NldF9pZH06cmVwb3J0UHJvYmxlbRKHAQoRTGlzdE5vdGlm'
    'aWNhdGlvbnMSKi5tb2JpbGVnYXRld2F5LnYxLkxpc3ROb3RpZmljYXRpb25zUmVxdWVzdBorLm'
    '1vYmlsZWdhdGV3YXkudjEuTGlzdE5vdGlmaWNhdGlvbnNSZXNwb25zZSIZgtPkkwITEhEvdjEv'
    'bm90aWZpY2F0aW9ucxJ0CghNYXJrUmVhZBIhLm1vYmlsZWdhdGV3YXkudjEuTWFya1JlYWRSZX'
    'F1ZXN0GiIubW9iaWxlZ2F0ZXdheS52MS5NYXJrUmVhZFJlc3BvbnNlIiGC0+STAhs6ASoiFi92'
    'MS9ub3RpZmljYXRpb25zOnJlYWQSegoLTWFya0FsbFJlYWQSJC5tb2JpbGVnYXRld2F5LnYxLk'
    '1hcmtBbGxSZWFkUmVxdWVzdBoiLm1vYmlsZWdhdGV3YXkudjEuTWFya1JlYWRSZXNwb25zZSIh'
    'gtPkkwIbIhkvdjEvbm90aWZpY2F0aW9uczpyZWFkQWxsEnsKDlJlZ2lzdGVyRGV2aWNlEicubW'
    '9iaWxlZ2F0ZXdheS52MS5SZWdpc3RlckRldmljZVJlcXVlc3QaKC5tb2JpbGVnYXRld2F5LnYx'
    'LlJlZ2lzdGVyRGV2aWNlUmVzcG9uc2UiFoLT5JMCEDoBKiILL3YxL2RldmljZXMSbgoOR2V0UH'
    'JlZmVyZW5jZXMSJy5tb2JpbGVnYXRld2F5LnYxLkdldFByZWZlcmVuY2VzUmVxdWVzdBoaLm1v'
    'YmlsZWdhdGV3YXkudjEuU2V0dGluZ3MiF4LT5JMCERIPL3YxL3ByZWZlcmVuY2VzEnEKDlNldF'
    'ByZWZlcmVuY2VzEicubW9iaWxlZ2F0ZXdheS52MS5TZXRQcmVmZXJlbmNlc1JlcXVlc3QaGi5t'
    'b2JpbGVnYXRld2F5LnYxLlNldHRpbmdzIhqC0+STAhQ6ASoaDy92MS9wcmVmZXJlbmNlcw==');
