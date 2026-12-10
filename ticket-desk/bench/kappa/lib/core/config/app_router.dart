import 'package:flutter/foundation.dart';
import 'package:go_router/go_router.dart';
import 'package:riverpod_annotation/riverpod_annotation.dart';

import '../../auth/sign_in_screen.dart';
import '../../features/devices/screens/devices_screen.dart';
import '../../features/devices/screens/report_problem_screen.dart';
import '../../features/help/screens/article_screen.dart';
import '../../features/help/screens/help_screen.dart';
import '../../features/home/screens/home_screen.dart';
import '../../features/inbox/screens/inbox_screen.dart';
import '../../features/settings/screens/settings_screen.dart';
import '../../features/shell/screens/main_shell.dart';
import '../../features/tickets/screens/new_ticket_screen.dart';
import '../../features/tickets/screens/ticket_detail_screen.dart';
import '../../features/tickets/screens/ticket_list_screen.dart';
import '../../state/auth/auth_store.dart';

part 'app_router.g.dart';

abstract final class AppRouter {
  static const String signIn = '/sign-in';
  static const String home = '/home';
  static const String tickets = '/tickets';
  static const String newTicket = '/tickets/new';
  static const String ticketDetail = '/tickets/:id';
  static const String help = '/help';
  static const String article = '/help/:id';
  static const String devices = '/devices';
  static const String reportProblem = '/devices/:id/report';
  static const String inbox = '/inbox';
  static const String settings = '/settings';

  static String ticketPath(String id) => '/tickets/${Uri.encodeComponent(id)}';

  static String articlePath(String id) => '/help/${Uri.encodeComponent(id)}';

  static String reportPath(String id) =>
      '/devices/${Uri.encodeComponent(id)}/report';

  static String? decideRedirect({
    required bool signedIn,
    required String location,
  }) {
    if (!signedIn) return location == signIn ? null : signIn;
    if (location == signIn || location == '/') return home;
    return null;
  }
}

@Riverpod(keepAlive: true)
GoRouter router(Ref ref) {
  final signedIn = ValueNotifier<bool>(ref.read(authStoreProvider) != null);
  ref.listen(
    authStoreProvider,
    (previous, next) => signedIn.value = next != null,
  );
  final router = GoRouter(
    initialLocation: AppRouter.home,
    refreshListenable: signedIn,
    redirect: (context, state) => AppRouter.decideRedirect(
      signedIn: signedIn.value,
      location: state.matchedLocation,
    ),
    routes: [
      GoRoute(
        path: AppRouter.signIn,
        builder: (context, state) => const SignInScreen(),
      ),
      StatefulShellRoute.indexedStack(
        builder: (context, state, shell) => MainShell(navigationShell: shell),
        branches: [
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: AppRouter.home,
                builder: (context, state) => const HomeScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: AppRouter.tickets,
                builder: (context, state) => const TicketListScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: AppRouter.help,
                builder: (context, state) => const HelpScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: AppRouter.devices,
                builder: (context, state) => const DevicesScreen(),
              ),
            ],
          ),
          StatefulShellBranch(
            routes: [
              GoRoute(
                path: AppRouter.inbox,
                builder: (context, state) => const InboxScreen(),
              ),
            ],
          ),
        ],
      ),
      GoRoute(
        path: AppRouter.newTicket,
        builder: (context, state) => const NewTicketScreen(),
      ),
      GoRoute(
        path: AppRouter.ticketDetail,
        builder: (context, state) =>
            TicketDetailScreen(ticketId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: AppRouter.article,
        builder: (context, state) =>
            ArticleScreen(articleId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: AppRouter.reportProblem,
        builder: (context, state) =>
            ReportProblemScreen(assetId: state.pathParameters['id']!),
      ),
      GoRoute(
        path: AppRouter.settings,
        builder: (context, state) => const SettingsScreen(),
      ),
    ],
  );
  ref.onDispose(() {
    router.dispose();
    signedIn.dispose();
  });
  return router;
}
