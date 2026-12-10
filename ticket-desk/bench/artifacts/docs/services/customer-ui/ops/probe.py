import html
import http.cookiejar
import re
import sys
import urllib.parse
import urllib.request

base = "http://127.0.0.1:15173"
login = sys.argv[1]
mode = sys.argv[2]

jar = http.cookiejar.CookieJar()
opener = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(jar))


def get(url, data=None, headers=None):
    req = urllib.request.Request(url, data=data, headers=headers or {"Accept": "text/html"})
    try:
        with opener.open(req) as resp:
            return resp.geturl(), resp.status, resp.read().decode("utf-8", "replace")
    except urllib.error.HTTPError as err:
        return err.geturl(), err.code, err.read().decode("utf-8", "replace")


url, status, body = get(base + "/auth/login?returnTo=/")
chosen = None
for form in re.findall(r"<form[^>]*>(.*?)</form>", body, re.S):
    if login in form:
        chosen = form
fields = {k: html.unescape(v) for k, v in re.findall(r'<input type="hidden" name="([^"]+)" value="([^"]*)"', chosen)}
get(urllib.parse.urljoin(url, "/authorize"), urllib.parse.urlencode(fields).encode())


def text(page):
    page = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", page, flags=re.S)
    page = re.sub(r"<[^>]+>", " ", page)
    return re.sub(r"\s+", " ", html.unescape(page)).strip()


def main(path):
    url, status, body = get(base + path)
    found = re.search(r"<main.*?</main>", body, re.S)
    return status, (found.group(0) if found else body)


if mode == "help":
    status, page = main("/help")
    cards = re.findall(r'href="/help/([^"]+)".*?ticket-card-title">([^<]*)<.*?<span>([^<]*)</span> <span>(\d+) found', page, re.S)
    print("H", " | ".join(f"{i}={t[:22]}/{c}/{n}" for i, t, c, n in cards))
    status, page = main("/inbox")
    print("I", status, text(page)[:160])
elif mode == "mix":
    status, page = main("/devices")
    print("D", re.findall(r'href="/tickets/new\?asset=([^"]+)"', page), text(page)[10:120])
    status, page = main("/settings")
    values = re.findall(r'name="(locale|timeZone)"[^>]*value="([^"]*)"|value="([^"]*)"[^>]*name="(locale|timeZone)"', page)
    print("S", values, page.count("checked"), page.count('type="checkbox"'))
    for title, category in (("VPN", "4"), ("VP", "4"), ("Email", "2"), ("Ema", "2")):
        data = urllib.parse.urlencode({"title": title, "category": category}).encode()
        url, status, body = get(base + "/tickets/new?/suggest", data, {"Accept": "application/json", "x-sveltekit-action": "true", "Origin": base})
        print("G", title, status, re.findall(r'"([^"]{6,40})"', body)[:4])
else:
    for path in mode.split(","):
        status, page = main(path)
        print(path, status, text(page))
