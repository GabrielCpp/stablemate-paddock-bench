from ostler.servicebook import Journey, Upload, away, clear, offline, online, returned, step, until
from services.kappa.phone.help import LeaveArticle, OpenArticle, OpenHelp, SayHelpful, SearchHelp, SearchInVain
from services.kappa.phone.home import CountDevices, Home
from services.kappa.phone.inbox import BackToInbox, HomeFromInbox, HomeWithNews, MarkAll, OpenBanner, OpenEntry, OpenInbox
from services.kappa.phone.proving.fixtures import JAM, a_comment_of_it, helpful_count, open_tickets
from services.kappa.phone.report import LeaveReport, OpenDevices, OpenTicketsFromDevices, SendReport, SendUndescribed, StartReport
from services.kappa.phone.settings import ChooseText, LeaveSettings, NameLanguage, OpenSettings, SignOut
from services.kappa.phone.tickets import (
    AnswerQuestion, ChoosePhoto, DescribeProblem, GoHome, LeaveTicket, LeaveTicketWithPhoto, NameProblem, OpenMyTickets,
    OpenPhotoChoice, OpenResolvedTicket, OpenTicket, OpenWaitingTicket, ReopenTicket, RetryTicket, SendAgain,
    SendNothing, SendTicketWithPhoto, ShowTickets, StartTicket, WriteReply,
)
from services.kappa.shared.actors import customer
from services.zeta.mobile_gateway.settings import ReadSettings, SettingsShown
from services.zeta.ticket.proving.fixtures import a_resolved_ticket, a_waiting_ticket, an_open_ticket
from services.zeta.ticket.tickets import ListMyTickets, MyTickets


class PhoneDeskU1(Journey):
    """Sign in and see where things stand"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U1"
    starts_empty = True

    def steps(self):
        yield clear("phone")
        yield step("Open the app and tap **Sign in with company account**. Finish on your company's page.")
        home = yield Home.by(customer)
        assert home.seen.has("text", "Ticket Desk")
        yield step("Read the screen. It says **Hello,** with your name.")
        assert home.seen.has("heading", "Hello, Dana Customer")
        yield step("Tap the **My devices** count. The **Devices** tab opens.")
        devices = yield CountDevices.by(customer, devices=3)
        assert devices.seen.has("heading", "My devices")
        yield step("Result: **Open tickets** reads 4, **My devices** reads 3, and three device cards are listed.")
        assert home.seen.has("button", "Open tickets: 4")
        assert home.seen.has("button", "My devices: 3")
        assert devices.seen.text.count("Warranty until") == 3
        mine = yield ListMyTickets.by(customer, expect=MyTickets)
        assert mine.total >= 4


class PhoneDeskU2(Journey):
    """Open a ticket"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U2"
    starts_empty = True

    def steps(self):
        yield clear("phone")
        yield Home.by(customer)
        yield step("Tap **Tickets**, then **New ticket**.")
        yield OpenMyTickets.by(customer)
        form = yield StartTicket.by(customer)
        assert form.seen.has("heading", "New ticket")
        yield step("Tap **Open ticket** with nothing typed. The form says **Enter a title** and **Describe the problem**.")
        refused = yield SendNothing.by(customer)
        assert "Enter a title" in refused.seen.text
        assert "Describe the problem" in refused.seen.text
        yield step("Type `Printer jams 1` under **Title**. Articles may show under **These articles may help**.")
        named = yield NameProblem.by(customer, title="Printer jams 1")
        assert named.seen.value("textbox", "Title") == "Printer jams 1"
        yield step("Type what happens under **Description**. Leave **Category** on **Software**.")
        described = yield DescribeProblem.by(customer, description="It stops at page 3")
        assert described.seen.value("textbox", "Description") == "It stops at page 3"
        yield step("To show it, tap **Add a photo**, then **Take a photo** or **Choose from gallery**, and wait for **Ready**.")
        choice = yield OpenPhotoChoice.by(customer)
        assert choice.seen.has("button", "Take a photo")
        assert choice.seen.has("button", "Choose from gallery")
        shown = yield ChoosePhoto.by(customer, gallery=Upload("jam.png", JAM))
        assert "Ready" in shown.seen.text
        yield step("Tap **Open ticket**. The **Ticket** screen shows your title and **Received**.")
        ticket = yield SendTicketWithPhoto.by(customer)
        assert "Printer jams 1" in ticket.seen.text
        assert "Received" in ticket.seen.text
        yield step("Go back to **My tickets**, then to **Home**.")
        mine = yield LeaveTicketWithPhoto.by(customer)
        assert mine.seen.has("heading", "My tickets")
        home = yield GoHome.by(customer)
        yield step("Result: `Printer jams 1` is the first card of **My tickets**, with **Received** and **Software**. **Open tickets** on **Home** reads 5.")
        assert mine.seen.has("button", "Printer jams 1, Received, Software")
        assert mine.seen.text.index("Printer jams 1") < mine.seen.text.index("Webcam is blurry")
        assert home.seen.has("button", "Open tickets: 5")


class PhoneDeskU3(Journey):
    """Report a problem with a device"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U3"
    starts_empty = True

    def steps(self):
        yield clear("phone")
        yield Home.by(customer)
        yield step("Tap **Devices**. Find the card of the ThinkBook 14 and tap **Report a problem**.")
        yield OpenDevices.by(customer)
        form = yield StartReport.by(customer, model="ThinkBook 14")
        assert form.seen.has("heading", "Report a problem")
        yield step("Type `Screen flickers` under **What is wrong?** and leave **Description** empty. Tap **Send report**. It says **Describe the problem**.")
        refused = yield SendUndescribed.by(customer, title="Screen flickers")
        assert "Describe the problem" in refused.seen.text
        yield step("Type a description and tap **Send report**. It says **Report sent. A ticket is open.**")
        ticket = yield SendReport.by(customer, description="It goes dark when I move the lid")
        assert "Report sent. A ticket is open." in ticket.seen.text
        yield step("Result: the ticket `Screen flickers` shows the ThinkBook 14 and `LT-1002` under **Devices**, and it is in **My tickets**.")
        assert "Screen flickers" in ticket.seen.text
        assert "ThinkBook 14" in ticket.seen.text
        assert "LT-1002" in ticket.seen.text
        yield LeaveReport.by(customer)
        mine = yield OpenTicketsFromDevices.by(customer)
        assert "Screen flickers, Received" in mine.seen.text


class PhoneDeskU4(Journey):
    """Answer IT on a ticket"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U4"
    starts_empty = True

    def steps(self):
        waiting = yield a_waiting_ticket()
        yield clear("phone")
        yield Home.by(customer)
        yield OpenMyTickets.by(customer)
        yield step("Tap the ticket in **My tickets**. Read the question under **Comments**.")
        ticket = yield OpenWaitingTicket.by(customer, title=waiting.title, status="Waiting for you", category="Access")
        assert "Which floor were you on?" in ticket.seen.text.split("Comments")[1]
        yield step("Look at **Service level**. It gives **Resolution by** and says **Timer paused while we wait for you**. No line gives a first response deadline.")
        assert "Resolution by" in ticket.seen.text
        assert "Timer paused while we wait for you" in ticket.seen.text
        assert "First response by" not in ticket.seen.text
        yield step("Type your answer under **Write a reply** and tap **Send reply**.")
        answered = yield AnswerQuestion.by(customer, reply="The third floor")
        assert "The third floor" in answered.seen.text
        yield step("Go back and open the ticket again.")
        yield LeaveTicket.by(customer)
        again = yield OpenTicket.by(customer, title=waiting.title, status="In progress", category="Access")
        assert again.seen.has("heading", "Ticket")
        yield step("Result: your answer is the last comment, marked **You**, and the status reads **In progress**.")
        said = again.seen.text.split("Comments")[1]
        assert "The third floor" in said
        assert "You" in said.split("Which floor were you on?")[1]
        assert "In progress" in again.seen.text


class PhoneDeskU5(Journey):
    """Reopen a resolved ticket"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U5"
    starts_empty = True

    def steps(self):
        resolved = yield a_resolved_ticket()
        yield clear("phone")
        before = yield Home.by(customer)
        yield OpenMyTickets.by(customer)
        yield step("Open the ticket. It shows **Resolved** and a **Reopen ticket** button.")
        ticket = yield OpenResolvedTicket.by(customer, title=resolved.title, status="Resolved", category="Access")
        assert "Resolved" in ticket.seen.text
        assert ticket.seen.has("button", "Reopen ticket")
        yield step("Tap **Reopen ticket**.")
        again = yield ReopenTicket.by(customer)
        assert again.seen.has("heading", "Ticket")
        yield step("Go to **Home**.")
        yield LeaveTicket.by(customer)
        home = yield GoHome.by(customer)
        assert home.seen.has("text", "Ticket Desk")
        yield step("Result: the ticket reads **Received**, the button is gone, and **Open tickets** on **Home** went up by 1.")
        assert "Received" in again.seen.text
        assert not again.seen.has("button", "Reopen ticket")
        assert open_tickets(home) == open_tickets(before) + 1


class PhoneDeskU6(Journey):
    """Find help and say whether it helped"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U6"
    starts_empty = True

    def steps(self):
        yield clear("phone")
        yield Home.by(customer)
        yield step("Tap **Help**. Articles are listed under **Help centre**.")
        centre = yield OpenHelp.by(customer)
        assert "Connect to the VPN from home" in centre.seen.text
        yield step("Type `zzzz` in **Search articles**. It says **No articles found.**")
        nothing = yield SearchInVain.by(customer, search="zzzz")
        assert nothing.seen.has("text", "No articles found.")
        yield step("Replace it with `shared folder`. **Request access to a shared folder** is listed.")
        found = yield SearchHelp.by(customer, search="shared folder")
        assert "Request access to a shared folder" in found.seen.text
        yield step("Tap it and read it. Note the number before **found this helpful**.")
        read = yield OpenArticle.by(customer, article="Request access to a shared folder", topic="Access")
        assert "found this helpful" in read.seen.text
        noted = helpful_count(read)
        yield step("Tap **Yes** under **Was this article helpful?** It says **Thanks for the feedback.**")
        thanked = yield SayHelpful.by(customer)
        assert "Thanks for the feedback." in thanked.seen.text
        yield step("Go back, open it again and tap **Yes**. It says **Something went wrong**.")
        yield LeaveArticle.by(customer)
        yield OpenArticle.by(customer, article="Request access to a shared folder", topic="Access")
        refused = yield SayHelpful.by(customer)
        assert "Something went wrong" in refused.seen.text
        yield step("Result: the number is one higher than you noted, and stays there after the second try.")
        assert helpful_count(thanked) == noted + 1
        assert helpful_count(refused) == noted + 1


class PhoneDeskU7(Journey):
    """Read what happened"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U7"
    starts_empty = True

    def steps(self):
        ticket = yield an_open_ticket()
        said = yield a_comment_of_it(ticket=ticket)
        yield clear("phone")
        yield Home.by(customer)
        yield step("Tap **Inbox**. The new entry is bold, and the tab shows a count.")
        inbox = yield OpenInbox.by(customer)
        assert said in inbox.seen.text
        assert inbox.seen.has("button", "Mark all read")
        yield step("Tap the entry. Its **Ticket** opens with the comment.")
        opened = yield OpenEntry.by(customer, subject=f"New comment on {ticket.id}", words=said)
        assert said in opened.seen.text.split("Comments")[1]
        yield step("Go back. The entry is no longer bold.")
        back = yield BackToInbox.by(customer)
        assert said in back.seen.text
        yield step("Tap **Mark all read** if it shows.")
        if back.seen.has("button", "Mark all read"):
            back = yield MarkAll.by(customer)
        assert back.seen.has("heading", "Inbox")
        yield step("Go to **Home**.")
        home = yield HomeFromInbox.by(customer)
        assert home.seen.has("text", "Ticket Desk")
        yield step("Result: no entry is bold, the tab has no count and **Unread** reads 0. With no news at all, the **Inbox** says **You are all caught up.**")
        assert not back.seen.has("button", "Mark all read")
        assert home.seen.has("button", "Unread: 0")


class PhoneDeskU8(Journey):
    """Come back to the app"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U8"
    starts_empty = True

    def steps(self):
        ticket = yield an_open_ticket()
        yield clear("phone")
        yield Home.by(customer)
        yield away("phone")
        said = yield a_comment_of_it(ticket=ticket)
        yield step("Return to the app.")
        yield returned("phone")
        news = yield until(HomeWithNews.by(customer), lambda screen: said in screen.seen.text, within="5 seconds")
        yield step("Watch the top of the screen. A banner gives the news within 5 seconds.")
        assert news.seen.has("button", f"New comment on {ticket.id}: {said}")
        assert news.seen.has("button", "Dismiss")
        yield step("Tap the banner. The ticket opens with the comment.")
        opened = yield OpenBanner.by(customer, subject=f"New comment on {ticket.id}", words=said)
        assert opened.seen.has("heading", "Ticket")
        yield step("Result: the comment is on the screen.")
        assert said in opened.seen.text.split("Comments")[1]


class PhoneDeskU9(Journey):
    """Carry on without a network"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U9"
    starts_empty = True

    def steps(self):
        kept = yield an_open_ticket()
        yield clear("phone")
        yield Home.by(customer)
        yield OpenMyTickets.by(customer)
        yield offline("phone")
        yield step("Tap **Tickets**, then a ticket. It says **Could not load:** with a reason, and shows **Retry**.")
        yield ShowTickets.by(customer)
        lost = yield OpenTicket.by(customer, title=kept.title, status="Received", category="Access")
        assert "Could not load:" in lost.seen.text
        assert lost.seen.has("button", "Retry")
        yield step("Turn the network on and tap **Retry**. The ticket shows.")
        yield online("phone")
        ticket = yield RetryTicket.by(customer)
        assert kept.title in ticket.seen.text
        yield step("Turn the network off, type a reply and tap **Send reply**. It says **Something went wrong**, and your words stay.")
        yield offline("phone")
        failed = yield WriteReply.by(customer, reply="Still not found")
        assert "Something went wrong" in failed.seen.text
        assert failed.seen.value("textbox", "Write a reply") == "Still not found"
        yield step("Turn the network on and tap **Send reply**.")
        yield online("phone")
        sent = yield SendAgain.by(customer)
        assert "Something went wrong" not in sent.seen.text
        yield step("Result: your reply is on the ticket once, and you were never asked to sign in again.")
        assert sent.seen.text.count("Still not found") == 1
        assert sent.seen.has("heading", "Ticket")


class PhoneDeskU10(Journey):
    """Change the settings and sign out"""

    manual = "systems/phone-desk/manuals/phone-desk.md#U10"
    starts_empty = True

    def steps(self):
        yield clear("phone")
        yield Home.by(customer)
        yield step("Tap the **Settings** button at the top.")
        settings = yield OpenSettings.by(customer)
        assert settings.seen.has("heading", "Settings")
        yield step("Under **Notifications**, untick **Text** for **New comments**. **In app** cannot be unticked.")
        chosen = yield ChooseText.by(customer, kind="New comments", text=False)
        assert "Something went wrong" not in chosen.seen.text
        yield step("Type `fr-CA` under **Language** and confirm on the keyboard.")
        named = yield NameLanguage.by(customer, language="fr-CA")
        assert named.seen.value("textbox", "Language") == "fr-CA"
        yield step("Go back and open **Settings** again.")
        yield LeaveSettings.by(customer)
        again = yield OpenSettings.by(customer)
        assert again.seen.has("heading", "Settings")
        yield step("Tap **Sign out**.")
        out = yield SignOut.by(customer)
        assert out.seen.has("heading", "Sign in")
        yield step("Result: **Text** was still unticked and **Language** still read `fr-CA`, and now the sign-in screen shows **Sign in with company account**.")
        assert again.seen.value("textbox", "Language") == "fr-CA"
        kept = yield ReadSettings.by(customer, expect=SettingsShown)
        assert next(each["sms"] for each in kept.channels if each["kind"] == "ticket.comment") is False
        assert out.seen.has("button", "Sign in with company account")
