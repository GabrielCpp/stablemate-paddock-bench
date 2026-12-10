import 'package:flutter/material.dart';

import '../config/context_extensions.dart';
import '../theme/design_system.dart';

class TicketSkeleton extends StatelessWidget {
  const TicketSkeleton({super.key, this.count = 4});

  final int count;

  @override
  Widget build(BuildContext context) {
    return ExcludeSemantics(
      child: ListView.separated(
        physics: const NeverScrollableScrollPhysics(),
        padding: const EdgeInsets.all(AppSpacing.md),
        itemCount: count,
        separatorBuilder: (_, _) => const SizedBox(height: AppSpacing.sm),
        itemBuilder: (context, index) => Container(
          height: 72,
          decoration: BoxDecoration(
            color: context.colors.surfaceContainerHighest,
            borderRadius: AppRadius.cardRadius,
          ),
        ),
      ),
    );
  }
}
