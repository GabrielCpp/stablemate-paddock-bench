// GENERATED CODE - DO NOT MODIFY BY HAND

part of 'attachment_uploader.dart';

// **************************************************************************
// RiverpodGenerator
// **************************************************************************

// GENERATED CODE - DO NOT MODIFY BY HAND
// ignore_for_file: type=lint, type=warning

@ProviderFor(attachmentUploader)
const attachmentUploaderProvider = AttachmentUploaderProvider._();

final class AttachmentUploaderProvider
    extends
        $FunctionalProvider<
          AttachmentUploader,
          AttachmentUploader,
          AttachmentUploader
        >
    with $Provider<AttachmentUploader> {
  const AttachmentUploaderProvider._()
    : super(
        from: null,
        argument: null,
        retry: null,
        name: r'attachmentUploaderProvider',
        isAutoDispose: false,
        dependencies: null,
        $allTransitiveDependencies: null,
      );

  @override
  String debugGetCreateSourceHash() => _$attachmentUploaderHash();

  @$internal
  @override
  $ProviderElement<AttachmentUploader> $createElement(
    $ProviderPointer pointer,
  ) => $ProviderElement(pointer);

  @override
  AttachmentUploader create(Ref ref) {
    return attachmentUploader(ref);
  }

  /// {@macro riverpod.override_with_value}
  Override overrideWithValue(AttachmentUploader value) {
    return $ProviderOverride(
      origin: this,
      providerOverride: $SyncValueProvider<AttachmentUploader>(value),
    );
  }
}

String _$attachmentUploaderHash() =>
    r'bd95dcab4cbf8b5fd47bcef644df95f9499a2c90';
