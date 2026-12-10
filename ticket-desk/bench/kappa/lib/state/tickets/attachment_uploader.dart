import 'package:fixnum/fixnum.dart';
import 'package:http/http.dart' as http;
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../api/zeta_api.dart';
import '../../auth/auth_providers.dart';
import '../../core/http/gateway_client.dart';
import '../../core/http/http_providers.dart';
import '../../core/http/storage_url.dart';
import 'photo_picker.dart';

part 'attachment_uploader.g.dart';

class AttachmentUploader {
  AttachmentUploader({
    required this.client,
    required this.httpClient,
    required this.rewrite,
  });

  final GatewayClient client;
  final http.Client httpClient;
  final Uri Function(Uri url) rewrite;

  Future<AttachmentInfo> upload(
    PickedPhoto photo, {
    String ticketId = '',
  }) async {
    final started = await client.startAttachmentUpload(
      StartAttachmentUploadRequest(
        ticketId: ticketId,
        fileName: photo.name,
        contentType: photo.contentType,
        size: Int64(photo.bytes.length),
      ),
    );
    final response = await httpClient.put(
      rewrite(Uri.parse(started.uploadUrl)),
      headers: {'content-type': photo.contentType},
      body: photo.bytes,
    );
    if (response.statusCode < 200 || response.statusCode >= 300) {
      throw StateError('Upload failed with status ${response.statusCode}');
    }
    return client.completeAttachmentUpload(started.attachment.id);
  }
}

@Riverpod(keepAlive: true)
AttachmentUploader attachmentUploader(Ref ref) {
  final config = ref.watch(appConfigProvider);
  final httpClient = http.Client();
  ref.onDispose(httpClient.close);
  return AttachmentUploader(
    client: ref.watch(gatewayClientProvider),
    httpClient: httpClient,
    rewrite: (url) => reachableStorageUrl(url, config),
  );
}
