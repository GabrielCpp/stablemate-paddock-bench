from ostler.servicebook import Journey, clear, step
from services.kappa.phone.home import CountDevices, Home
from services.kappa.phone.report import LeaveReport, OpenDevices, OpenTicketsFromDevices, SendReport, SendUndescribed, StartReport
from services.kappa.phone.tickets import ClosePhotoChoice, DescribeProblem, GoHome, LeaveTicket, NameProblem, OpenMyTickets, OpenPhotoChoice, SendNothing, SendTicket, StartTicket
from services.kappa.shared.actors import customer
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
        yield ClosePhotoChoice.by(customer)
        yield step("Tap **Open ticket**. The **Ticket** screen shows your title and **Received**.")
        ticket = yield SendTicket.by(customer)
        assert "Printer jams 1" in ticket.seen.text
        assert "Received" in ticket.seen.text
        yield step("Go back to **My tickets**, then to **Home**.")
        mine = yield LeaveTicket.by(customer)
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
