import 'package:flutter/material.dart';

import '../../api/zeta_api.dart';
import '../config/context_extensions.dart';
import '../config/ticket_status.dart';

class ArticleTile extends StatelessWidget {
  const ArticleTile({super.key, required this.article, required this.onTap});

  final ArticleSummary article;
  final VoidCallback onTap;

  @override
  Widget build(BuildContext context) {
    return ListTile(
      leading: const Icon(Icons.menu_book_outlined),
      title: Text(article.title),
      subtitle: Text(categoryLabel(context.l10n, article.category)),
      trailing: const Icon(Icons.chevron_right),
      onTap: onTap,
    );
  }
}
