import 'package:protobuf/protobuf.dart';

import '../../api/zeta_api.dart';
import 'gateway_http.dart';

class GatewayClient {
  GatewayClient(this._http);

  final GatewayHttp _http;

  Future<T> _call<T extends GeneratedMessage>(
    T reply,
    String method,
    String path, {
    Map<String, String> query = const {},
    GeneratedMessage? body,
  }) async {
    final json = await _http.send(
      method,
      path,
      query: query,
      body: body?.toProto3Json(),
    );
    reply.mergeFromProto3Json(json, ignoreUnknownFields: true);
    return reply;
  }

  Map<String, String> _query(Map<String, Object?> values) => {
    for (final entry in values.entries)
      if (entry.value != null &&
          entry.value != '' &&
          entry.value != 0 &&
          entry.value != false)
        entry.key: '${entry.value}',
  };

  String _id(String value) => Uri.encodeComponent(value);

  Future<GetHomeResponse> getHome() =>
      _call(GetHomeResponse(), 'GET', '/v1/home');

  Future<ListMyTicketsResponse> listMyTickets({
    int pageSize = 50,
    String pageToken = '',
  }) => _call(
    ListMyTicketsResponse(),
    'GET',
    '/v1/tickets',
    query: _query({'page_size': pageSize, 'page_token': pageToken}),
  );

  Future<GetTicketDetailResponse> getTicketDetail(String ticketId) =>
      _call(GetTicketDetailResponse(), 'GET', '/v1/tickets/${_id(ticketId)}');

  Future<CreateTicketResponse> createTicket(CreateTicketRequest request) =>
      _call(CreateTicketResponse(), 'POST', '/v1/tickets', body: request);

  Future<SuggestArticlesResponse> suggestArticles({
    required String title,
    String category = '',
  }) => _call(
    SuggestArticlesResponse(),
    'GET',
    '/v1/articles:suggest',
    query: _query({'title': title, 'category': category}),
  );

  Future<TicketComment> addComment(AddCommentRequest request) => _call(
    TicketComment(),
    'POST',
    '/v1/tickets/${_id(request.ticketId)}/comments',
    body: request,
  );

  Future<TicketSummary> reopenTicket(String ticketId) =>
      _call(TicketSummary(), 'POST', '/v1/tickets/${_id(ticketId)}:reopen');

  Future<StartAttachmentUploadResponse> startAttachmentUpload(
    StartAttachmentUploadRequest request,
  ) => _call(
    StartAttachmentUploadResponse(),
    'POST',
    '/v1/attachments:start',
    body: request,
  );

  Future<AttachmentInfo> completeAttachmentUpload(String attachmentId) => _call(
    AttachmentInfo(),
    'POST',
    '/v1/attachments/${_id(attachmentId)}:complete',
  );

  Future<GetAttachmentUrlResponse> getAttachmentUrl(String attachmentId) =>
      _call(
        GetAttachmentUrlResponse(),
        'GET',
        '/v1/attachments/${_id(attachmentId)}/url',
      );

  Future<SearchKnowledgeResponse> searchKnowledge(
    String query, {
    int pageSize = 20,
    String pageToken = '',
  }) => _call(
    SearchKnowledgeResponse(),
    'GET',
    '/v1/articles',
    query: _query({
      'query': query,
      'page_size': pageSize,
      'page_token': pageToken,
    }),
  );

  Future<Article> getArticle(String articleId) =>
      _call(Article(), 'GET', '/v1/articles/${_id(articleId)}');

  Future<Article> rateArticle(String articleId, {required bool helpful}) =>
      _call(
        Article(),
        'POST',
        '/v1/articles/${_id(articleId)}:rate',
        body: RateArticleRequest(articleId: articleId, helpful: helpful),
      );

  Future<ListMyAssetsResponse> listMyAssets() =>
      _call(ListMyAssetsResponse(), 'GET', '/v1/assets');

  Future<AssetCard> getAsset(String assetId) =>
      _call(AssetCard(), 'GET', '/v1/assets/${_id(assetId)}');

  Future<TicketSummary> reportAssetProblem(ReportAssetProblemRequest request) =>
      _call(
        TicketSummary(),
        'POST',
        '/v1/assets/${_id(request.assetId)}:reportProblem',
        body: request,
      );

  Future<ListNotificationsResponse> listNotifications({
    int pageSize = 50,
    String pageToken = '',
    bool unreadOnly = false,
  }) => _call(
    ListNotificationsResponse(),
    'GET',
    '/v1/notifications',
    query: _query({
      'page_size': pageSize,
      'page_token': pageToken,
      'unread_only': unreadOnly,
    }),
  );

  Future<MarkReadResponse> markRead(Iterable<String> ids) => _call(
    MarkReadResponse(),
    'POST',
    '/v1/notifications:read',
    body: MarkReadRequest(ids: ids),
  );

  Future<MarkReadResponse> markAllRead() =>
      _call(MarkReadResponse(), 'POST', '/v1/notifications:readAll');

  Future<RegisterDeviceResponse> registerDevice(
    RegisterDeviceRequest request,
  ) => _call(RegisterDeviceResponse(), 'POST', '/v1/devices', body: request);

  Future<Settings> getPreferences() =>
      _call(Settings(), 'GET', '/v1/preferences');

  Future<Settings> setPreferences(Settings settings) => _call(
    Settings(),
    'PUT',
    '/v1/preferences',
    body: SetPreferencesRequest(settings: settings),
  );
}
