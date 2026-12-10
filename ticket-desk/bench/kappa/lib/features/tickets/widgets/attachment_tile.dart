import 'package:flutter/material.dart';

import '../../../api/zeta_api.dart';
import '../../../core/config/context_extensions.dart';
import '../../../core/config/format.dart';

class AttachmentTile extends StatelessWidget {
  const AttachmentTile({
    super.key,
    required this.attachment,
    required this.onOpen,
  });

  final AttachmentInfo attachment;
  final VoidCallback onOpen;

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    final note = switch (attachment.scanStatus) {
      'pending' => l10n.scanPending,
      'blocked' => l10n.scanBlocked,
      _ => '',
    };
    final size = formatBytes(attachment.size.toInt());
    return ListTile(
      dense: true,
      contentPadding: EdgeInsets.zero,
      leading: const Icon(Icons.attach_file),
      title: Text(attachment.fileName),
      subtitle: Text(note.isEmpty ? size : '$size · $note'),
      enabled: attachment.downloadable,
      onTap: attachment.downloadable ? onOpen : null,
    );
  }
}
