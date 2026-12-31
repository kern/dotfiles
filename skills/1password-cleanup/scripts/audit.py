"""List cleanup candidates in a vault. Read-only, and never prints secrets.

audit.py --vault ID [--against ID ...] [--words REGEX]

--against  also look for duplicates in these vaults
--words    flag items whose title or non-secret fields match, such as an old project
"""
import argparse
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import history, host, list_items, missing_from, read_items, short_url, urls, value

parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
parser.add_argument("--vault", required=True)
parser.add_argument("--against", nargs="+", action="extend", default=[])
parser.add_argument("--words")
args = parser.parse_args()

listed = list_items(args.vault)
items = read_items(listed)
others = dict(items)
for vault in args.against:
    others.update(read_items(list_items(vault)))
words = re.compile(args.words, re.I) if args.words else None


def same_login(a, b):
    user = value(a, "username").lower()
    if not user or user != value(b, "username").lower():
        return False
    shared = {host(u) for u in urls(a)} & {host(u) for u in urls(b)} - {""}
    return bool(shared) or a["title"].lower() == b["title"].lower()


def compare(a, b):
    where = "" if b["vault"]["id"] == args.vault else f" in {b['vault'].get('name') or b['vault']['id']}"
    mine, theirs = value(a, "password"), value(b, "password")
    if mine == theirs:
        extra = missing_from(a, b)
        state = "same password" + (f", only here: {', '.join(extra)}" if extra else ", nothing extra here")
    elif mine in history(b):
        state = "this password is the older one"
    elif theirs in history(a):
        state = "this password is the newer one"
    else:
        state = "different passwords"
    return f"duplicate of {b['title']} [{b['id']}]{where}: {state}"


print(f"{len(items)} items")
for item in sorted(items.values(), key=lambda i: i["title"].lower()):
    notes = []
    if item["category"] == "LOGIN":
        links = urls(item)
        if not links:
            notes.append("no website")
        if not value(item, "username"):
            notes.append("no username")
        if not value(item, "password"):
            notes.append("no password")
        notes += [f"shorten website to {short_url(u)}" for u in links if short_url(u) != u]
        if any(u.startswith("http://") for u in links):
            notes.append("http website")
        if len(links) > 1:
            notes.append(f"{len(links)} websites")
        notes += [compare(item, o) for o in others.values()
                  if o["id"] != item["id"] and o["category"] == "LOGIN" and same_login(item, o)]
    for field in item.get("fields", []):
        if field.get("value") and re.search(r"expir|valid (thru|until)", field.get("label") or "", re.I) \
                and field["type"] in ("MONTH_YEAR", "DATE"):
            notes.append(f"{field['label']} {field['value']} (created {item['created_at'][:7]})")
    if words:
        plain = [item["title"]] + [f["value"] for f in item.get("fields", [])
                                   if f.get("value") and f["type"] != "CONCEALED"]
        hits = {m.group(0).lower() for text in plain for m in words.finditer(text)}
        if hits:
            notes.append("mentions " + ", ".join(sorted(hits)))
    if re.search(r"\(.*\)|\.(com|org|net|io)$", item["title"]):
        notes.append("check name")
    if item.get("tags"):
        notes.append("tags: " + ", ".join(item["tags"]))
    who = value(item, "username") if item["category"] == "LOGIN" else item["category"].replace("_", " ").lower()
    print(f"\n{item['title']} | {who} | {', '.join(host(u) for u in urls(item))} | updated {item['updated_at'][:10]} | {item['id']}")
    for note in notes:
        print(f"  - {note}")
