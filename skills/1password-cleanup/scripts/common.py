"""Helpers shared by audit.py and apply.py. Secrets stay in memory."""
import json
import os
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlsplit

STANDARD = {"username", "password", "notesPlain"}


def op(*args, stdin=None):
    if not os.environ.get("OP_ACCOUNT"):
        sys.exit("Set OP_ACCOUNT first, so the right account is used.")
    source = {"input": stdin} if stdin else {"stdin": subprocess.DEVNULL}
    return subprocess.run(["op", *args], capture_output=True, text=True, **source)


def write(*args):
    """Run a write, retrying while another write is in progress."""
    for _ in range(5):
        result = op(*args)
        if result.returncode == 0 or "409" not in result.stderr:
            break
        time.sleep(3)
    return result


def list_items(vault):
    result = op("item", "list", "--vault", vault, "--format", "json")
    if result.returncode:
        sys.exit(result.stderr.strip()[:300])
    return json.loads(result.stdout)


def _read_chunk(items):
    wanted = [{"id": i["id"], "vault": {"id": i["vault"]["id"]}} for i in items]
    result = op("item", "get", "-", "--format", "json", stdin=json.dumps(wanted))
    if result.returncode:
        sys.exit(result.stderr.strip()[:300])
    # op prints one JSON object after another.
    decoder, text, at, found = json.JSONDecoder(), result.stdout, 0, []
    while True:
        while at < len(text) and text[at].isspace():
            at += 1
        if at >= len(text):
            return found
        value, at = decoder.raw_decode(text, at)
        found += value if isinstance(value, list) else [value]


def read_items(items):
    """Full items by ID."""
    chunks = [items[n:n + 60] for n in range(0, len(items), 60)]
    with ThreadPoolExecutor(4) as pool:
        full = {x["id"]: x for chunk in pool.map(_read_chunk, chunks) for x in chunk}
    if len(full) != len(items):
        sys.exit(f"Read {len(full)} of {len(items)} items. Try again.")
    return full


def value(item, field_id):
    return next((f.get("value") or "" for f in item.get("fields", []) if f["id"] == field_id), "")


def history(item):
    field = next((f for f in item.get("fields", []) if f["id"] == "password"), {})
    return (field.get("password_details") or {}).get("history") or []


def urls(item):
    """Websites, primary first. op can list them in another order."""
    links = sorted(item.get("urls") or [], key=lambda u: not u.get("primary"))
    return [u.get("href", "") for u in links]


def short_url(url):
    """Scheme and host only. Other schemes are left alone."""
    parts = urlsplit(url if "://" in url else "https://" + url)
    if parts.scheme.lower() not in ("http", "https") or not parts.hostname:
        return url
    port = f":{parts.port}" if parts.port else ""
    return f"{parts.scheme.lower()}://{parts.hostname}{port}"


def host(url):
    name = urlsplit(url if "://" in url else "https://" + url).hostname or ""
    return name.removeprefix("www.")


def contents(item):
    """Fields and attachments, ignoring blank fields, which the app may drop."""
    fields = sorted(
        json.dumps([f["id"], f.get("label"), f["type"], f["value"], (f.get("section") or {}).get("id")])
        for f in item.get("fields", []) if f.get("value")
    )
    files = sorted(f["id"] for f in item.get("files") or [])
    return item["category"], fields, sorted(history(item)), files


def missing_from(item, kept):
    """Names of things in item that kept doesn't have. Values are never returned."""
    have = {f["value"] for f in kept.get("fields", []) if f.get("value")} | set(history(kept))
    names = [f.get("label") or f["id"] or "unnamed field"
             for f in item.get("fields", []) if f.get("value") and f["value"] not in have]
    if set(history(item)) - have:
        names.append("password history")
    if item.get("files"):
        names.append("attachments")
    if {host(u) for u in urls(item)} - {host(u) for u in urls(kept)}:
        names.append("website")
    return names
