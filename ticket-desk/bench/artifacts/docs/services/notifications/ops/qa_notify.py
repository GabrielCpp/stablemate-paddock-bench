import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

ADDRESS = os.environ.get("NOTIFICATIONS_ADDR", "localhost:50053")
OIDC = os.environ.get("OIDC_MOCK_URL", "http://localhost:9000")
SERVICE = "notifications.v1.NotificationsService"
GRPCURL_IMAGE = "fullstorydev/grpcurl:v1.9.1"
UNKNOWN_ID = "0" * 32


def log(message):
    print(message, file=sys.stderr, flush=True)


def grpcurl_argv():
    if shutil.which("grpcurl"):
        return ["grpcurl"]
    return ["docker", "run", "--rm", "--network", "host", GRPCURL_IMAGE]


def service_token():
    token = os.environ.get("SERVICE_TOKEN", "")
    if token:
        return token
    out = subprocess.run(
        ["docker", "exec", "zeta-notifications-api-1", "printenv", "SERVICE_TOKEN"],
        check=True, capture_output=True, text=True,
    )
    return out.stdout.strip()


def user_token(login):
    with urllib.request.urlopen(f"{OIDC}/tokens/{login}", timeout=10) as resp:
        return resp.read().decode().strip()


def call(method, token, request):
    argv = grpcurl_argv() + [
        "-plaintext",
        "-emit-defaults",
        "-H", f"authorization: Bearer {token}",
        "-d", json.dumps(request),
        ADDRESS,
        f"{SERVICE}/{method}",
    ]
    out = subprocess.run(argv, capture_output=True, text=True)
    if out.returncode != 0:
        raise SystemExit(f"{method} failed: {out.stderr.strip()}")
    return json.loads(out.stdout or "{}")


def notification_id(event_id, recipient):
    return hashlib.sha256(f"{event_id}|{recipient}".encode()).hexdigest()[:32]


def wait_for(token, wanted, timeout=90):
    deadline = time.time() + timeout
    while time.time() < deadline:
        ids = set()
        page_token = ""
        for _ in range(len(wanted) // 100 + 2):
            page = call("ListNotifications", token, {"page_size": 100, "page_token": page_token})
            ids |= {n.get("id") for n in page.get("notifications", [])}
            page_token = page.get("nextPageToken") or page.get("next_page_token") or ""
            if wanted <= ids or not page_token:
                break
        if wanted <= ids:
            return
        time.sleep(0.5)
    raise SystemExit(f"notifications {sorted(wanted)} never landed")


def send(args):
    svc = service_token()
    token = user_token(args.recipient)
    stamp = time.time_ns()
    sent = []
    for index in range(args.count):
        title = f"{args.title} {stamp}-{index + 1}"
        recipients = [args.recipient] * args.copies + args.also
        reply = call("SendNotification", svc, {
            "recipient_ids": recipients,
            "kind": args.kind,
            "title": title,
            "body": args.body,
            "ticket_id": args.ticket,
        })
        event_id = reply.get("eventId") or reply.get("event_id")
        nid = notification_id(event_id, args.recipient)
        log(f"sent {title} as {nid}")
        if not args.no_wait and not args.batch:
            wait_for(token, {nid})
        sent.append({"id": nid, "title": title, "event_id": event_id})
    if args.batch and not args.no_wait:
        wait_for(token, {n["id"] for n in sent}, timeout=300)
    if args.mark:
        reply = call("MarkRead", token, {"ids": [n["id"] for n in sent[-args.mark:]]})
        log(f"marked {reply.get('marked')}")
    first, last = sent[0], sent[-1]
    out = {
        "count": len(sent),
        "first_id": first["id"],
        "first_title": first["title"],
        "first_event": first["event_id"],
        "second_id": sent[min(1, len(sent) - 1)]["id"],
        "last_id": last["id"],
        "last_title": last["title"],
        "ids": [n["id"] for n in sent],
        "first_only": [first["id"]],
        "first_twice": [first["id"], first["id"]],
        "first_and_last": [first["id"], last["id"]],
        "first_and_second": [first["id"], sent[min(1, len(sent) - 1)]["id"]],
        "unknown_and_last": [UNKNOWN_ID, last["id"]],
    }
    print(json.dumps(out))


def device(args):
    token = user_token(args.login)
    push_token = f"qa-device-{time.time_ns()}"
    reply = call("RegisterDevice", token, {
        "platform": args.platform,
        "push_token": push_token,
        "app_version": args.app_version,
    })
    log(f"registered {reply.get('pushToken')}")
    if args.unregister:
        call("UnregisterDevice", token, {"push_token": push_token})
        log(f"unregistered {push_token}")
    print(json.dumps({"push_token": push_token}))


def fetch_json(url):
    with urllib.request.urlopen(url, timeout=10) as resp:
        return json.loads(resp.read().decode() or "[]")


def providers(args):
    sms_text = f"{args.title}: {args.body}" if args.body else args.title
    deadline = time.time() + 60
    sms_ok = push_ok = False
    while time.time() < deadline:
        messages = fetch_json(f"{args.messaging}/messages")
        sms_ok = any(m.get("to") == args.phone and m.get("body") == sms_text for m in messages)
        pushes = fetch_json(f"{args.push}/sent")
        push_ok = any(
            p.get("token") == args.push_token
            and p.get("platform") == args.platform
            and p.get("title") == args.title
            and p.get("body") == args.body
            and (p.get("data") or {}).get("notification_id") == args.id
            and (p.get("data") or {}).get("kind") == args.kind
            for p in pushes
        )
        if sms_ok and push_ok:
            log(f"sms {sms_text!r} reached {args.phone}, push reached {args.push_token}")
            return
        time.sleep(0.5)
    raise SystemExit(f"providers missed the notification: sms={sms_ok} push={push_ok}")


def fresh(args):
    print(json.dumps({"value": f"{args.prefix}-{time.time_ns()}"}))


def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("send")
    p.add_argument("--recipient", required=True)
    p.add_argument("--kind", required=True)
    p.add_argument("--title", default="QA notice")
    p.add_argument("--body", default="")
    p.add_argument("--ticket", default="")
    p.add_argument("--count", type=int, default=1)
    p.add_argument("--copies", type=int, default=1)
    p.add_argument("--also", nargs="*", default=[])
    p.add_argument("--mark", type=int, default=0)
    p.add_argument("--delay", type=float, default=0)
    p.add_argument("--no-wait", action="store_true")
    p.add_argument("--batch", action="store_true")
    p.set_defaults(run=send)

    p = sub.add_parser("device")
    p.add_argument("--login", required=True)
    p.add_argument("--platform", default="ios")
    p.add_argument("--app-version", default="2.0.0")
    p.add_argument("--unregister", action="store_true")
    p.set_defaults(run=device)

    p = sub.add_parser("providers")
    p.add_argument("--id", required=True)
    p.add_argument("--title", required=True)
    p.add_argument("--body", default="")
    p.add_argument("--kind", required=True)
    p.add_argument("--phone", required=True)
    p.add_argument("--push-token", required=True)
    p.add_argument("--platform", required=True)
    p.add_argument("--messaging", default="http://localhost:9100")
    p.add_argument("--push", default="http://localhost:9200")
    p.set_defaults(run=providers)

    p = sub.add_parser("fresh")
    p.add_argument("--prefix", default="qa")
    p.set_defaults(run=fresh)

    args = parser.parse_args()
    if getattr(args, "delay", 0):
        time.sleep(args.delay)
    args.run(args)


if __name__ == "__main__":
    main()
