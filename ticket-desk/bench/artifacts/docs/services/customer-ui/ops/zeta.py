import base64
import json
import struct
import subprocess
import sys
import tempfile
import time
import urllib.request

OIDC = "http://127.0.0.1:19000"
TICKET = "127.0.0.1:51051/ticket.v1.TicketService"
NOTIFICATIONS = "127.0.0.1:51053/notifications.v1.NotificationsService"
KNOWLEDGE = "127.0.0.1:51056/knowledge.v1.KnowledgeService"
USER = "127.0.0.1:51052/user.v1.UserService"
AGENT = "alex@example.com"
SERVICE_TOKEN = "fake-service-token-from-compose-0003"


def token(login):
    raw = urllib.request.urlopen(f"{OIDC}/tokens/{login}").read().decode()
    try:
        data = json.loads(raw)
    except ValueError:
        return raw.strip()
    if isinstance(data, str):
        return data
    for key in ("access_token", "accessToken", "token"):
        if key in data:
            return data[key]
    raise SystemExit(f"no token in {raw[:200]}")


def subject(login):
    payload = token(login).split(".")[1]
    return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4)))["sub"]


def varint(value):
    out = b""
    while True:
        byte = value & 0x7F
        value >>= 7
        if value:
            out += bytes([byte | 0x80])
        else:
            return out + bytes([byte])


def text(field, value):
    data = value.encode()
    return varint(field << 3 | 2) + varint(len(data)) + data


def number(field, value):
    return varint(field << 3) + varint(value)


def read_varint(data, i):
    shift = result = 0
    while True:
        byte = data[i]
        i += 1
        result |= (byte & 0x7F) << shift
        shift += 7
        if not byte & 0x80:
            return result, i


def decode(data):
    fields, i = {}, 0
    while i < len(data):
        key, i = read_varint(data, i)
        field, kind = key >> 3, key & 7
        if kind == 0:
            value, i = read_varint(data, i)
        elif kind == 2:
            size, i = read_varint(data, i)
            value, i = data[i : i + size], i + size
        elif kind == 1:
            value, i = data[i : i + 8], i + 8
        elif kind == 5:
            value, i = data[i : i + 4], i + 4
        else:
            raise SystemExit(f"wire type {kind}")
        fields.setdefault(field, value)
    return fields


def call(bearer, method, message):
    frame = b"\x00" + struct.pack(">I", len(message)) + message
    with tempfile.NamedTemporaryFile() as headers:
        result = subprocess.run(
            [
                "curl", "-sS", "--http2-prior-knowledge", "-X", "POST",
                "-H", "content-type: application/grpc", "-H", "te: trailers",
                "-H", f"authorization: Bearer {bearer}",
                "-D", headers.name, "--data-binary", "@-", "-o", "-",
                f"http://{method}",
            ],
            input=frame, capture_output=True, check=True,
        )
        meta = " ".join(open(headers.name, "rb").read().decode("latin-1").lower().split())
    if "grpc-status:" in meta and "grpc-status: 0" not in meta:
        raise RuntimeError(f"{method} failed: {meta[-300:]}")
    return decode(result.stdout[5:]) if len(result.stdout) >= 5 else {}


def fresh(prefix):
    return f"{prefix} {time.time_ns()}"


def ticket_for(customer, title):
    body = text(1, title) + text(2, "Opened by the book fixture.") + number(3, 2) + number(4, 2)
    return call(token(customer), f"{TICKET}/CreateTicket", body)[1].decode()


def send(customer, title):
    message = text(1, subject(customer)) + text(2, "ticket.comment") + text(3, title) + text(4, "Sent by the book fixture.")
    try:
        call(token(AGENT), f"{NOTIFICATIONS}/SendNotification", message)
    except RuntimeError:
        call(SERVICE_TOKEN, f"{NOTIFICATIONS}/SendNotification", message)


def unread(customer):
    return call(token(customer), f"{NOTIFICATIONS}/ListUnread", number(1, 50)).get(3, 0)


def main():
    kind = sys.argv[1]
    if kind == "plain":
        title = fresh(sys.argv[3])
        ticket = ticket_for(sys.argv[2], title)
        print(json.dumps({"id": ticket, "title": title}))
    elif kind == "resolved":
        title = fresh(sys.argv[3])
        ticket = ticket_for(sys.argv[2], title)
        agent = token(AGENT)
        call(agent, f"{TICKET}/AssignTicket", text(1, ticket) + text(2, subject(AGENT)))
        call(agent, f"{TICKET}/TransitionTicket", text(1, ticket) + number(2, 3))
        call(agent, f"{TICKET}/TransitionTicket", text(1, ticket) + number(2, 5) + text(3, "Fixed by the book fixture."))
        print(json.dumps({"id": ticket, "title": title}))
    elif kind == "replied":
        title = fresh(sys.argv[3])
        ticket = ticket_for(sys.argv[2], title)
        reply = f"Agent reply {time.time_ns()}"
        call(token(AGENT), f"{TICKET}/AddComment", text(1, ticket) + text(2, reply))
        print(json.dumps({"id": ticket, "title": title, "reply": reply}))
    elif kind == "article":
        title = fresh(sys.argv[2])
        agent = token(AGENT)
        body = text(1, title) + text(2, "Restart the printer, then clear the queue.") + text(3, "other")
        article = call(agent, f"{KNOWLEDGE}/CreateArticle", body)[1].decode()
        call(agent, f"{KNOWLEDGE}/PublishArticle", text(1, article))
        print(json.dumps({"id": article, "title": title}))
    elif kind == "notify":
        customer, title = sys.argv[2], fresh(sys.argv[3])
        call(token(customer), f"{NOTIFICATIONS}/MarkAllRead", b"")
        send(customer, title)
        for _ in range(60):
            if unread(customer) == 1:
                break
            time.sleep(1)
        else:
            raise SystemExit("the notification never reached the inbox")
        print(json.dumps({"title": title}))
    elif kind == "zone":
        customer = sys.argv[2]
        prefs = call(token(customer), f"{USER}/GetPreferences", text(1, subject(customer)))
        current = prefs.get(3, b"").decode()
        print(json.dumps({"zone": "Europe/Berlin" if current == "Europe/Lisbon" else "Europe/Lisbon"}))
    elif kind == "stream":
        customer, prefix = sys.argv[2], sys.argv[3]
        while True:
            send(customer, f"{prefix} {time.time_ns()}")
            time.sleep(2)


main()
