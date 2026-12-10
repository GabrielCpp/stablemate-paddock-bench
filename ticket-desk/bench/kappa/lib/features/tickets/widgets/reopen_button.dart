import 'package:flutter/material.dart';

import '../../../core/config/context_extensions.dart';

class ReopenButton extends StatefulWidget {
  const ReopenButton({super.key, required this.onReopen});

  final Future<void> Function() onReopen;

  @override
  State<ReopenButton> createState() => _ReopenButtonState();
}

class _ReopenButtonState extends State<ReopenButton> {
  bool _busy = false;

  Future<void> _reopen() async {
    setState(() => _busy = true);
    final messenger = ScaffoldMessenger.of(context);
    final failure = context.l10n.actionFailed;
    try {
      await widget.onReopen();
    } on Exception catch (error) {
      messenger.showSnackBar(
        SnackBar(content: Text(failure(error.toString()))),
      );
    } finally {
      if (mounted) setState(() => _busy = false);
    }
  }

  @override
  Widget build(BuildContext context) {
    return FilledButton.icon(
      onPressed: _busy ? null : _reopen,
      icon: _busy
          ? const SizedBox(
              width: 18,
              height: 18,
              child: CircularProgressIndicator(strokeWidth: 2),
            )
          : const Icon(Icons.replay),
      label: Text(context.l10n.reopenTicket),
    );
  }
}
