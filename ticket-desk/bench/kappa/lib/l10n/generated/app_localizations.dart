import 'dart:async';

import 'package:flutter/foundation.dart';
import 'package:flutter/widgets.dart';
import 'package:flutter_localizations/flutter_localizations.dart';
import 'package:intl/intl.dart' as intl;

import 'app_localizations_en.dart';

// ignore_for_file: type=lint

/// Callers can lookup localized strings with an instance of AppLocalizations
/// returned by `AppLocalizations.of(context)`.
///
/// Applications need to include `AppLocalizations.delegate()` in their app's
/// `localizationDelegates` list, and the locales they support in the app's
/// `supportedLocales` list. For example:
///
/// ```dart
/// import 'generated/app_localizations.dart';
///
/// return MaterialApp(
///   localizationsDelegates: AppLocalizations.localizationsDelegates,
///   supportedLocales: AppLocalizations.supportedLocales,
///   home: MyApplicationHome(),
/// );
/// ```
///
/// ## Update pubspec.yaml
///
/// Please make sure to update your pubspec.yaml to include the following
/// packages:
///
/// ```yaml
/// dependencies:
///   # Internationalization support.
///   flutter_localizations:
///     sdk: flutter
///   intl: any # Use the pinned version from flutter_localizations
///
///   # Rest of dependencies
/// ```
///
/// ## iOS Applications
///
/// iOS applications define key application metadata, including supported
/// locales, in an Info.plist file that is built into the application bundle.
/// To configure the locales supported by your app, you’ll need to edit this
/// file.
///
/// First, open your project’s ios/Runner.xcworkspace Xcode workspace file.
/// Then, in the Project Navigator, open the Info.plist file under the Runner
/// project’s Runner folder.
///
/// Next, select the Information Property List item, select Add Item from the
/// Editor menu, then select Localizations from the pop-up menu.
///
/// Select and expand the newly-created Localizations item then, for each
/// locale your application supports, add a new item and select the locale
/// you wish to add from the pop-up menu in the Value field. This list should
/// be consistent with the languages listed in the AppLocalizations.supportedLocales
/// property.
abstract class AppLocalizations {
  AppLocalizations(String locale)
    : localeName = intl.Intl.canonicalizedLocale(locale.toString());

  final String localeName;

  static AppLocalizations of(BuildContext context) {
    return Localizations.of<AppLocalizations>(context, AppLocalizations)!;
  }

  static const LocalizationsDelegate<AppLocalizations> delegate =
      _AppLocalizationsDelegate();

  /// A list of this localizations delegate along with the default localizations
  /// delegates.
  ///
  /// Returns a list of localizations delegates containing this delegate along with
  /// GlobalMaterialLocalizations.delegate, GlobalCupertinoLocalizations.delegate,
  /// and GlobalWidgetsLocalizations.delegate.
  ///
  /// Additional delegates can be added by appending to this list in
  /// MaterialApp. This list does not have to be used at all if a custom list
  /// of delegates is preferred or required.
  static const List<LocalizationsDelegate<dynamic>> localizationsDelegates =
      <LocalizationsDelegate<dynamic>>[
        delegate,
        GlobalMaterialLocalizations.delegate,
        GlobalCupertinoLocalizations.delegate,
        GlobalWidgetsLocalizations.delegate,
      ];

  /// A list of this localizations delegate's supported locales.
  static const List<Locale> supportedLocales = <Locale>[Locale('en')];

  /// No description provided for @appTitle.
  ///
  /// In en, this message translates to:
  /// **'Ticket Desk'**
  String get appTitle;

  /// No description provided for @signInTitle.
  ///
  /// In en, this message translates to:
  /// **'Sign in'**
  String get signInTitle;

  /// No description provided for @signInSubtitle.
  ///
  /// In en, this message translates to:
  /// **'Continue with your company account.'**
  String get signInSubtitle;

  /// No description provided for @signInButton.
  ///
  /// In en, this message translates to:
  /// **'Sign in with company account'**
  String get signInButton;

  /// No description provided for @signOut.
  ///
  /// In en, this message translates to:
  /// **'Sign out'**
  String get signOut;

  /// No description provided for @signInFailed.
  ///
  /// In en, this message translates to:
  /// **'Sign-in failed: {reason}'**
  String signInFailed(String reason);

  /// No description provided for @tabHome.
  ///
  /// In en, this message translates to:
  /// **'Home'**
  String get tabHome;

  /// No description provided for @tabTickets.
  ///
  /// In en, this message translates to:
  /// **'Tickets'**
  String get tabTickets;

  /// No description provided for @tabHelp.
  ///
  /// In en, this message translates to:
  /// **'Help'**
  String get tabHelp;

  /// No description provided for @tabDevices.
  ///
  /// In en, this message translates to:
  /// **'Devices'**
  String get tabDevices;

  /// No description provided for @tabInbox.
  ///
  /// In en, this message translates to:
  /// **'Inbox'**
  String get tabInbox;

  /// No description provided for @homeGreeting.
  ///
  /// In en, this message translates to:
  /// **'Hello, {name}'**
  String homeGreeting(String name);

  /// No description provided for @homeOpenTickets.
  ///
  /// In en, this message translates to:
  /// **'Open tickets'**
  String get homeOpenTickets;

  /// No description provided for @homeUnread.
  ///
  /// In en, this message translates to:
  /// **'Unread'**
  String get homeUnread;

  /// No description provided for @homeDevices.
  ///
  /// In en, this message translates to:
  /// **'My devices'**
  String get homeDevices;

  /// No description provided for @homeNoOpenTickets.
  ///
  /// In en, this message translates to:
  /// **'Nothing open right now.'**
  String get homeNoOpenTickets;

  /// No description provided for @homeNewestArticles.
  ///
  /// In en, this message translates to:
  /// **'New in the help centre'**
  String get homeNewestArticles;

  /// No description provided for @seeAll.
  ///
  /// In en, this message translates to:
  /// **'See all'**
  String get seeAll;

  /// No description provided for @myTickets.
  ///
  /// In en, this message translates to:
  /// **'My tickets'**
  String get myTickets;

  /// No description provided for @newTicket.
  ///
  /// In en, this message translates to:
  /// **'New ticket'**
  String get newTicket;

  /// No description provided for @sortNewestFirst.
  ///
  /// In en, this message translates to:
  /// **'Show newest first'**
  String get sortNewestFirst;

  /// No description provided for @sortOldestFirst.
  ///
  /// In en, this message translates to:
  /// **'Show oldest first'**
  String get sortOldestFirst;

  /// No description provided for @noTicketsTitle.
  ///
  /// In en, this message translates to:
  /// **'No tickets yet'**
  String get noTicketsTitle;

  /// No description provided for @noTicketsBody.
  ///
  /// In en, this message translates to:
  /// **'Open a ticket when something needs IT support.'**
  String get noTicketsBody;

  /// No description provided for @loadFailed.
  ///
  /// In en, this message translates to:
  /// **'Could not load: {reason}'**
  String loadFailed(String reason);

  /// No description provided for @retry.
  ///
  /// In en, this message translates to:
  /// **'Retry'**
  String get retry;

  /// No description provided for @refresh.
  ///
  /// In en, this message translates to:
  /// **'Refresh'**
  String get refresh;

  /// No description provided for @titleLabel.
  ///
  /// In en, this message translates to:
  /// **'Title'**
  String get titleLabel;

  /// No description provided for @titleRequired.
  ///
  /// In en, this message translates to:
  /// **'Enter a title'**
  String get titleRequired;

  /// No description provided for @titleTooLong.
  ///
  /// In en, this message translates to:
  /// **'Keep the title under 120 characters'**
  String get titleTooLong;

  /// No description provided for @descriptionLabel.
  ///
  /// In en, this message translates to:
  /// **'Description'**
  String get descriptionLabel;

  /// No description provided for @descriptionRequired.
  ///
  /// In en, this message translates to:
  /// **'Describe the problem'**
  String get descriptionRequired;

  /// No description provided for @categoryLabel.
  ///
  /// In en, this message translates to:
  /// **'Category'**
  String get categoryLabel;

  /// No description provided for @priorityLabel.
  ///
  /// In en, this message translates to:
  /// **'Priority'**
  String get priorityLabel;

  /// No description provided for @priorityLow.
  ///
  /// In en, this message translates to:
  /// **'Low'**
  String get priorityLow;

  /// No description provided for @priorityNormal.
  ///
  /// In en, this message translates to:
  /// **'Normal'**
  String get priorityNormal;

  /// No description provided for @deviceLabel.
  ///
  /// In en, this message translates to:
  /// **'Device (optional)'**
  String get deviceLabel;

  /// No description provided for @addPhoto.
  ///
  /// In en, this message translates to:
  /// **'Add a photo'**
  String get addPhoto;

  /// No description provided for @takePhoto.
  ///
  /// In en, this message translates to:
  /// **'Take a photo'**
  String get takePhoto;

  /// No description provided for @chooseFromGallery.
  ///
  /// In en, this message translates to:
  /// **'Choose from gallery'**
  String get chooseFromGallery;

  /// No description provided for @attachmentsLabel.
  ///
  /// In en, this message translates to:
  /// **'Attachments'**
  String get attachmentsLabel;

  /// No description provided for @attachmentUploading.
  ///
  /// In en, this message translates to:
  /// **'Uploading'**
  String get attachmentUploading;

  /// No description provided for @attachmentFailed.
  ///
  /// In en, this message translates to:
  /// **'Upload failed'**
  String get attachmentFailed;

  /// No description provided for @attachmentReady.
  ///
  /// In en, this message translates to:
  /// **'Ready'**
  String get attachmentReady;

  /// No description provided for @removeAttachment.
  ///
  /// In en, this message translates to:
  /// **'Remove'**
  String get removeAttachment;

  /// No description provided for @suggestedArticles.
  ///
  /// In en, this message translates to:
  /// **'These articles may help'**
  String get suggestedArticles;

  /// No description provided for @submitTicket.
  ///
  /// In en, this message translates to:
  /// **'Open ticket'**
  String get submitTicket;

  /// No description provided for @ticketDetail.
  ///
  /// In en, this message translates to:
  /// **'Ticket'**
  String get ticketDetail;

  /// No description provided for @assignedTo.
  ///
  /// In en, this message translates to:
  /// **'Assigned to {agent}'**
  String assignedTo(String agent);

  /// No description provided for @unassigned.
  ///
  /// In en, this message translates to:
  /// **'Not assigned yet'**
  String get unassigned;

  /// No description provided for @slaHeading.
  ///
  /// In en, this message translates to:
  /// **'Service level'**
  String get slaHeading;

  /// No description provided for @slaResponseDue.
  ///
  /// In en, this message translates to:
  /// **'First response by {when}'**
  String slaResponseDue(String when);

  /// No description provided for @slaResolutionDue.
  ///
  /// In en, this message translates to:
  /// **'Resolution by {when}'**
  String slaResolutionDue(String when);

  /// No description provided for @slaBreached.
  ///
  /// In en, this message translates to:
  /// **'Past due'**
  String get slaBreached;

  /// No description provided for @slaPaused.
  ///
  /// In en, this message translates to:
  /// **'Timer paused while we wait for you'**
  String get slaPaused;

  /// No description provided for @attachmentsHeading.
  ///
  /// In en, this message translates to:
  /// **'Attachments'**
  String get attachmentsHeading;

  /// No description provided for @noAttachments.
  ///
  /// In en, this message translates to:
  /// **'No attachments'**
  String get noAttachments;

  /// No description provided for @scanPending.
  ///
  /// In en, this message translates to:
  /// **'Scan pending'**
  String get scanPending;

  /// No description provided for @scanBlocked.
  ///
  /// In en, this message translates to:
  /// **'Blocked'**
  String get scanBlocked;

  /// No description provided for @devicesHeading.
  ///
  /// In en, this message translates to:
  /// **'Devices'**
  String get devicesHeading;

  /// No description provided for @comments.
  ///
  /// In en, this message translates to:
  /// **'Comments'**
  String get comments;

  /// No description provided for @noComments.
  ///
  /// In en, this message translates to:
  /// **'No comments yet'**
  String get noComments;

  /// No description provided for @commentLabel.
  ///
  /// In en, this message translates to:
  /// **'Write a reply'**
  String get commentLabel;

  /// No description provided for @sendComment.
  ///
  /// In en, this message translates to:
  /// **'Send reply'**
  String get sendComment;

  /// No description provided for @reopenTicket.
  ///
  /// In en, this message translates to:
  /// **'Reopen ticket'**
  String get reopenTicket;

  /// No description provided for @you.
  ///
  /// In en, this message translates to:
  /// **'You'**
  String get you;

  /// No description provided for @statusOpen.
  ///
  /// In en, this message translates to:
  /// **'Open'**
  String get statusOpen;

  /// No description provided for @statusTriaged.
  ///
  /// In en, this message translates to:
  /// **'Triaged'**
  String get statusTriaged;

  /// No description provided for @statusInProgress.
  ///
  /// In en, this message translates to:
  /// **'In progress'**
  String get statusInProgress;

  /// No description provided for @statusWaitingOnCustomer.
  ///
  /// In en, this message translates to:
  /// **'Waiting on you'**
  String get statusWaitingOnCustomer;

  /// No description provided for @statusResolved.
  ///
  /// In en, this message translates to:
  /// **'Resolved'**
  String get statusResolved;

  /// No description provided for @statusClosed.
  ///
  /// In en, this message translates to:
  /// **'Closed'**
  String get statusClosed;

  /// No description provided for @statusCancelled.
  ///
  /// In en, this message translates to:
  /// **'Cancelled'**
  String get statusCancelled;

  /// No description provided for @statusUnknown.
  ///
  /// In en, this message translates to:
  /// **'Unknown'**
  String get statusUnknown;

  /// No description provided for @categoryHardware.
  ///
  /// In en, this message translates to:
  /// **'Hardware'**
  String get categoryHardware;

  /// No description provided for @categorySoftware.
  ///
  /// In en, this message translates to:
  /// **'Software'**
  String get categorySoftware;

  /// No description provided for @categoryAccess.
  ///
  /// In en, this message translates to:
  /// **'Access'**
  String get categoryAccess;

  /// No description provided for @categoryNetwork.
  ///
  /// In en, this message translates to:
  /// **'Network'**
  String get categoryNetwork;

  /// No description provided for @categoryOther.
  ///
  /// In en, this message translates to:
  /// **'Other'**
  String get categoryOther;

  /// No description provided for @categoryUnknown.
  ///
  /// In en, this message translates to:
  /// **'Unspecified'**
  String get categoryUnknown;

  /// No description provided for @dismiss.
  ///
  /// In en, this message translates to:
  /// **'Dismiss'**
  String get dismiss;

  /// No description provided for @openTicket.
  ///
  /// In en, this message translates to:
  /// **'Open ticket'**
  String get openTicket;

  /// No description provided for @actionFailed.
  ///
  /// In en, this message translates to:
  /// **'Something went wrong: {reason}'**
  String actionFailed(String reason);

  /// No description provided for @helpTitle.
  ///
  /// In en, this message translates to:
  /// **'Help centre'**
  String get helpTitle;

  /// No description provided for @searchHint.
  ///
  /// In en, this message translates to:
  /// **'Search articles'**
  String get searchHint;

  /// No description provided for @noArticles.
  ///
  /// In en, this message translates to:
  /// **'No articles found.'**
  String get noArticles;

  /// No description provided for @articleTitle.
  ///
  /// In en, this message translates to:
  /// **'Article'**
  String get articleTitle;

  /// No description provided for @articleHelpfulQuestion.
  ///
  /// In en, this message translates to:
  /// **'Was this article helpful?'**
  String get articleHelpfulQuestion;

  /// No description provided for @yes.
  ///
  /// In en, this message translates to:
  /// **'Yes'**
  String get yes;

  /// No description provided for @no.
  ///
  /// In en, this message translates to:
  /// **'No'**
  String get no;

  /// No description provided for @ratingThanks.
  ///
  /// In en, this message translates to:
  /// **'Thanks for the feedback.'**
  String get ratingThanks;

  /// No description provided for @helpfulCount.
  ///
  /// In en, this message translates to:
  /// **'{count} found this helpful'**
  String helpfulCount(String count);

  /// No description provided for @devicesTitle.
  ///
  /// In en, this message translates to:
  /// **'My devices'**
  String get devicesTitle;

  /// No description provided for @noDevices.
  ///
  /// In en, this message translates to:
  /// **'No devices are assigned to you.'**
  String get noDevices;

  /// No description provided for @deviceWarranty.
  ///
  /// In en, this message translates to:
  /// **'Warranty until {date}'**
  String deviceWarranty(String date);

  /// No description provided for @reportProblem.
  ///
  /// In en, this message translates to:
  /// **'Report a problem'**
  String get reportProblem;

  /// No description provided for @reportTitleLabel.
  ///
  /// In en, this message translates to:
  /// **'What is wrong?'**
  String get reportTitleLabel;

  /// No description provided for @reportSend.
  ///
  /// In en, this message translates to:
  /// **'Send report'**
  String get reportSend;

  /// No description provided for @reportSent.
  ///
  /// In en, this message translates to:
  /// **'Report sent. A ticket is open.'**
  String get reportSent;

  /// No description provided for @inboxTitle.
  ///
  /// In en, this message translates to:
  /// **'Inbox'**
  String get inboxTitle;

  /// No description provided for @markAllRead.
  ///
  /// In en, this message translates to:
  /// **'Mark all read'**
  String get markAllRead;

  /// No description provided for @noNotifications.
  ///
  /// In en, this message translates to:
  /// **'You are all caught up.'**
  String get noNotifications;

  /// No description provided for @settingsTitle.
  ///
  /// In en, this message translates to:
  /// **'Settings'**
  String get settingsTitle;

  /// No description provided for @notificationsHeading.
  ///
  /// In en, this message translates to:
  /// **'Notifications'**
  String get notificationsHeading;

  /// No description provided for @channelPush.
  ///
  /// In en, this message translates to:
  /// **'Push'**
  String get channelPush;

  /// No description provided for @channelSms.
  ///
  /// In en, this message translates to:
  /// **'Text'**
  String get channelSms;

  /// No description provided for @channelInApp.
  ///
  /// In en, this message translates to:
  /// **'In app'**
  String get channelInApp;

  /// No description provided for @inAppAlwaysOn.
  ///
  /// In en, this message translates to:
  /// **'In-app notifications are always on.'**
  String get inAppAlwaysOn;

  /// No description provided for @localeLabel.
  ///
  /// In en, this message translates to:
  /// **'Language'**
  String get localeLabel;

  /// No description provided for @timeZoneLabel.
  ///
  /// In en, this message translates to:
  /// **'Time zone'**
  String get timeZoneLabel;

  /// No description provided for @saved.
  ///
  /// In en, this message translates to:
  /// **'Saved'**
  String get saved;

  /// No description provided for @kindTicketAssigned.
  ///
  /// In en, this message translates to:
  /// **'Ticket assigned'**
  String get kindTicketAssigned;

  /// No description provided for @kindTicketStatus.
  ///
  /// In en, this message translates to:
  /// **'Ticket status changes'**
  String get kindTicketStatus;

  /// No description provided for @kindTicketComment.
  ///
  /// In en, this message translates to:
  /// **'New comments'**
  String get kindTicketComment;

  /// No description provided for @kindTicketMention.
  ///
  /// In en, this message translates to:
  /// **'Mentions'**
  String get kindTicketMention;

  /// No description provided for @kindSlaBreachWarning.
  ///
  /// In en, this message translates to:
  /// **'Deadline warnings'**
  String get kindSlaBreachWarning;

  /// No description provided for @kindSlaBreached.
  ///
  /// In en, this message translates to:
  /// **'Missed deadlines'**
  String get kindSlaBreached;

  /// No description provided for @kindAssetAssigned.
  ///
  /// In en, this message translates to:
  /// **'Device assigned'**
  String get kindAssetAssigned;

  /// No description provided for @kindReportReady.
  ///
  /// In en, this message translates to:
  /// **'Reports'**
  String get kindReportReady;

  /// No description provided for @kindOther.
  ///
  /// In en, this message translates to:
  /// **'Other updates'**
  String get kindOther;
}

class _AppLocalizationsDelegate
    extends LocalizationsDelegate<AppLocalizations> {
  const _AppLocalizationsDelegate();

  @override
  Future<AppLocalizations> load(Locale locale) {
    return SynchronousFuture<AppLocalizations>(lookupAppLocalizations(locale));
  }

  @override
  bool isSupported(Locale locale) =>
      <String>['en'].contains(locale.languageCode);

  @override
  bool shouldReload(_AppLocalizationsDelegate old) => false;
}

AppLocalizations lookupAppLocalizations(Locale locale) {
  // Lookup logic when only language code is specified.
  switch (locale.languageCode) {
    case 'en':
      return AppLocalizationsEn();
  }

  throw FlutterError(
    'AppLocalizations.delegate failed to load unsupported locale "$locale". This is likely '
    'an issue with the localizations generation tool. Please file an issue '
    'on GitHub with a reproducible sample app and the gen-l10n configuration '
    'that was used.',
  );
}
