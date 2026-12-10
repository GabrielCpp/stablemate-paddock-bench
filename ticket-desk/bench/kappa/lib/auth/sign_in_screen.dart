import 'package:flutter/material.dart';
import 'package:flutter_riverpod/misc.dart';

import '../core/config/context_extensions.dart';
import '../core/theme/design_system.dart';
import '../core/widgets/screen.dart';
import '../state/auth/sign_in_view_model.dart';

class SignInScreen extends Screen<SignInViewModel, SignInViewState> {
  const SignInScreen({super.key});

  @override
  ProviderListenable<SignInViewState> get viewModelProvider =>
      signInViewModelProvider;

  @override
  Widget buildScreen(BuildContext context, SignInViewState state) {
    final l10n = context.l10n;
    return Scaffold(
      body: SafeArea(
        child: Center(
          child: SingleChildScrollView(
            padding: const EdgeInsets.all(AppSpacing.lg),
            child: ConstrainedBox(
              constraints: const BoxConstraints(maxWidth: 420),
              child: Column(
                crossAxisAlignment: CrossAxisAlignment.stretch,
                children: [
                  Icon(
                    Icons.support_agent,
                    size: 64,
                    color: context.colors.primary,
                  ),
                  const SizedBox(height: AppSpacing.md),
                  Semantics(
                    header: true,
                    child: Text(
                      l10n.signInTitle,
                      style: context.textTheme.headlineMedium,
                      textAlign: TextAlign.center,
                    ),
                  ),
                  const SizedBox(height: AppSpacing.sm),
                  Text(
                    l10n.signInSubtitle,
                    style: context.textTheme.bodyMedium,
                    textAlign: TextAlign.center,
                  ),
                  if (state.submitError.isNotEmpty) ...[
                    const SizedBox(height: AppSpacing.md),
                    Semantics(
                      liveRegion: true,
                      child: Text(
                        l10n.signInFailed(state.submitError),
                        style: context.textTheme.bodyMedium?.copyWith(
                          color: context.colors.error,
                        ),
                      ),
                    ),
                  ],
                  const SizedBox(height: AppSpacing.lg),
                  FilledButton(
                    onPressed: state.isSubmitting ? null : state.actions.signIn,
                    child: state.isSubmitting
                        ? const SizedBox(
                            width: 20,
                            height: 20,
                            child: CircularProgressIndicator(strokeWidth: 2),
                          )
                        : Text(l10n.signInButton),
                  ),
                ],
              ),
            ),
          ),
        ),
      ),
    );
  }
}
