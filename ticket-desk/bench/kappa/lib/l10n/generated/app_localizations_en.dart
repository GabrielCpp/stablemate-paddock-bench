// ignore: unused_import
import 'package:intl/intl.dart' as intl;
import 'app_localizations.dart';

// ignore_for_file: type=lint

/// The translations for English (`en`).
class AppLocalizationsEn extends AppLocalizations {
  AppLocalizationsEn([String locale = 'en']) : super(locale);

  @override
  String get appTitle => 'Ticket Desk';

  @override
  String get signInTitle => 'Sign in';

  @override
  String get signInSubtitle => 'Continue with your company account.';

  @override
  String get signInButton => 'Sign in with company account';

  @override
  String get signOut => 'Sign out';

  @override
  String signInFailed(String reason) {
    return 'Sign-in failed: $reason';
  }

  @override
  String get tabHome => 'Home';

  @override
  String get tabTickets => 'Tickets';

  @override
  String get tabHelp => 'Help';

  @override
  String get tabDevices => 'Devices';

  @override
  String get tabInbox => 'Inbox';

  @override
  String homeGreeting(String name) {
    return 'Hello, $name';
  }

  @override
  String get homeOpenTickets => 'Open tickets';

  @override
  String get homeUnread => 'Unread';

  @override
  String get homeDevices => 'My devices';

  @override
  String get homeNoOpenTickets => 'Nothing open right now.';

  @override
  String get homeNewestArticles => 'New in the help centre';

  @override
  String get seeAll => 'See all';

  @override
  String get myTickets => 'My tickets';

  @override
  String get newTicket => 'New ticket';

  @override
  String get sortNewestFirst => 'Show newest first';

  @override
  String get sortOldestFirst => 'Show oldest first';

  @override
  String get noTicketsTitle => 'No tickets yet';

  @override
  String get noTicketsBody => 'Open a ticket when something needs IT support.';

  @override
  String loadFailed(String reason) {
    return 'Could not load: $reason';
  }

  @override
  String get retry => 'Retry';

  @override
  String get refresh => 'Refresh';

  @override
  String get titleLabel => 'Title';

  @override
  String get titleRequired => 'Enter a title';

  @override
  String get titleTooLong => 'Keep the title under 120 characters';

  @override
  String get descriptionLabel => 'Description';

  @override
  String get descriptionRequired => 'Describe the problem';

  @override
  String get categoryLabel => 'Category';

  @override
  String get priorityLabel => 'Priority';

  @override
  String get priorityLow => 'Low';

  @override
  String get priorityNormal => 'Normal';

  @override
  String get deviceLabel => 'Device (optional)';

  @override
  String get addPhoto => 'Add a photo';

  @override
  String get takePhoto => 'Take a photo';

  @override
  String get chooseFromGallery => 'Choose from gallery';

  @override
  String get attachmentsLabel => 'Attachments';

  @override
  String get attachmentUploading => 'Uploading';

  @override
  String get attachmentFailed => 'Upload failed';

  @override
  String get attachmentReady => 'Ready';

  @override
  String get removeAttachment => 'Remove';

  @override
  String get suggestedArticles => 'These articles may help';

  @override
  String get submitTicket => 'Open ticket';

  @override
  String get ticketDetail => 'Ticket';

  @override
  String assignedTo(String agent) {
    return 'Assigned to $agent';
  }

  @override
  String get unassigned => 'Not assigned yet';

  @override
  String get slaHeading => 'Service level';

  @override
  String slaResponseDue(String when) {
    return 'First response by $when';
  }

  @override
  String slaResolutionDue(String when) {
    return 'Resolution by $when';
  }

  @override
  String get slaBreached => 'Past due';

  @override
  String get slaPaused => 'Timer paused while we wait for you';

  @override
  String get attachmentsHeading => 'Attachments';

  @override
  String get noAttachments => 'No attachments';

  @override
  String get scanPending => 'Scan pending';

  @override
  String get scanBlocked => 'Blocked';

  @override
  String get devicesHeading => 'Devices';

  @override
  String get comments => 'Comments';

  @override
  String get noComments => 'No comments yet';

  @override
  String get commentLabel => 'Write a reply';

  @override
  String get sendComment => 'Send reply';

  @override
  String get reopenTicket => 'Reopen ticket';

  @override
  String get you => 'You';

  @override
  String get statusOpen => 'Open';

  @override
  String get statusTriaged => 'Triaged';

  @override
  String get statusInProgress => 'In progress';

  @override
  String get statusWaitingOnCustomer => 'Waiting on you';

  @override
  String get statusResolved => 'Resolved';

  @override
  String get statusClosed => 'Closed';

  @override
  String get statusCancelled => 'Cancelled';

  @override
  String get statusUnknown => 'Unknown';

  @override
  String get categoryHardware => 'Hardware';

  @override
  String get categorySoftware => 'Software';

  @override
  String get categoryAccess => 'Access';

  @override
  String get categoryNetwork => 'Network';

  @override
  String get categoryOther => 'Other';

  @override
  String get categoryUnknown => 'Unspecified';

  @override
  String get dismiss => 'Dismiss';

  @override
  String get openTicket => 'Open ticket';

  @override
  String actionFailed(String reason) {
    return 'Something went wrong: $reason';
  }

  @override
  String get helpTitle => 'Help centre';

  @override
  String get searchHint => 'Search articles';

  @override
  String get noArticles => 'No articles found.';

  @override
  String get articleTitle => 'Article';

  @override
  String get articleHelpfulQuestion => 'Was this article helpful?';

  @override
  String get yes => 'Yes';

  @override
  String get no => 'No';

  @override
  String get ratingThanks => 'Thanks for the feedback.';

  @override
  String helpfulCount(String count) {
    return '$count found this helpful';
  }

  @override
  String get devicesTitle => 'My devices';

  @override
  String get noDevices => 'No devices are assigned to you.';

  @override
  String deviceWarranty(String date) {
    return 'Warranty until $date';
  }

  @override
  String get reportProblem => 'Report a problem';

  @override
  String get reportTitleLabel => 'What is wrong?';

  @override
  String get reportSend => 'Send report';

  @override
  String get reportSent => 'Report sent. A ticket is open.';

  @override
  String get inboxTitle => 'Inbox';

  @override
  String get markAllRead => 'Mark all read';

  @override
  String get noNotifications => 'You are all caught up.';

  @override
  String get settingsTitle => 'Settings';

  @override
  String get notificationsHeading => 'Notifications';

  @override
  String get channelPush => 'Push';

  @override
  String get channelSms => 'Text';

  @override
  String get channelInApp => 'In app';

  @override
  String get inAppAlwaysOn => 'In-app notifications are always on.';

  @override
  String get localeLabel => 'Language';

  @override
  String get timeZoneLabel => 'Time zone';

  @override
  String get saved => 'Saved';

  @override
  String get kindTicketAssigned => 'Ticket assigned';

  @override
  String get kindTicketStatus => 'Ticket status changes';

  @override
  String get kindTicketComment => 'New comments';

  @override
  String get kindTicketMention => 'Mentions';

  @override
  String get kindSlaBreachWarning => 'Deadline warnings';

  @override
  String get kindSlaBreached => 'Missed deadlines';

  @override
  String get kindAssetAssigned => 'Device assigned';

  @override
  String get kindReportReady => 'Reports';

  @override
  String get kindOther => 'Other updates';
}
