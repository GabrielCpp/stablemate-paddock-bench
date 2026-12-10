import 'package:flutter/material.dart';
import 'package:flutter/semantics.dart';
import 'package:flutter_riverpod/misc.dart';

import '../../../api/zeta_api.dart' as api;
import '../../../core/config/context_extensions.dart';
import '../../../core/theme/design_system.dart';
import '../../../core/widgets/screen.dart';
import '../../../state/notifications/notification_banner_view_model.dart';

class NotificationBannerHost
    extends Screen<NotificationBannerViewModel, NotificationBannerViewState> {
  const NotificationBannerHost({
    super.key,
    required this.child,
    required this.onOpenTicket,
  });

  final Widget child;
  final void Function(String ticketId) onOpenTicket;

  @override
  ProviderListenable<NotificationBannerViewState> get viewModelProvider =>
      notificationBannerViewModelProvider;

  @override
  Widget buildScreen(BuildContext context, NotificationBannerViewState state) {
    final current = state.current;
    return Stack(
      children: [
        child,
        Positioned(
          top: 0,
          left: 0,
          right: 0,
          child: SafeArea(
            child: AnimatedSwitcher(
              duration: AppDurations.medium,
              child: current == null
                  ? const SizedBox.shrink(key: ValueKey('no-banner'))
                  : _Banner(
                      key: ValueKey(current.id),
                      notification: current,
                      onDismiss: state.actions.dismiss,
                      onOpen: () {
                        state.actions.dismiss();
                        if (current.ticketId.isNotEmpty) {
                          onOpenTicket(current.ticketId);
                        }
                      },
                    ),
            ),
          ),
        ),
      ],
    );
  }
}

String _summary(api.InboxItem item) {
  return item.body.isEmpty ? item.title : '${item.title}: ${item.body}';
}

class _Banner extends StatefulWidget {
  const _Banner({
    super.key,
    required this.notification,
    required this.onDismiss,
    required this.onOpen,
  });

  final api.InboxItem notification;
  final VoidCallback onDismiss;
  final VoidCallback onOpen;

  @override
  State<_Banner> createState() => _BannerState();
}

class _BannerState extends State<_Banner> {
  @override
  void didChangeDependencies() {
    super.didChangeDependencies();
    SemanticsService.sendAnnouncement(
      View.of(context),
      _summary(widget.notification),
      Directionality.of(context),
    );
  }

  @override
  Widget build(BuildContext context) {
    final l10n = context.l10n;
    return Padding(
      padding: const EdgeInsets.all(AppSpacing.sm),
      child: Material(
        color: context.colors.inverseSurface,
        elevation: 6,
        borderRadius: AppRadius.cardRadius,
        child: Semantics(
          liveRegion: true,
          child: Row(
            children: [
              Expanded(
                child: InkWell(
                  borderRadius: AppRadius.cardRadius,
                  onTap: widget.onOpen,
                  child: Padding(
                    padding: const EdgeInsets.all(AppSpacing.md),
                    child: Row(
                      children: [
                        Icon(
                          Icons.notifications_active,
                          color: context.colors.onInverseSurface,
                        ),
                        const SizedBox(width: AppSpacing.md),
                        Expanded(
                          child: Text(
                            _summary(widget.notification),
                            style: context.textTheme.bodyMedium?.copyWith(
                              color: context.colors.onInverseSurface,
                            ),
                          ),
                        ),
                      ],
                    ),
                  ),
                ),
              ),
              Semantics(
                button: true,
                label: l10n.dismiss,
                child: InkResponse(
                  onTap: widget.onDismiss,
                  radius: 24,
                  child: SizedBox(
                    width: kMinInteractiveDimension,
                    height: kMinInteractiveDimension,
                    child: ExcludeSemantics(
                      child: Icon(
                        Icons.close,
                        color: context.colors.onInverseSurface,
                      ),
                    ),
                  ),
                ),
              ),
            ],
          ),
        ),
      ),
    );
  }
}
