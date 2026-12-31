"""Apply an approved cleanup plan. Dry run unless --apply is given.

apply.py plan.json [--apply]

{"edits":   [{"id": "...", "vault": "...", "title": "New", "url": "https://...", "tags": []}],
 "archive": [{"id": "...", "vault": "...", "keep": {"id": "...", "vault": "..."}},
             {"id": "...", "vault": "...", "reviewed": true}]}

In edits, title, url and tags are each optional, and url replaces the primary website.
An archive entry with "keep" is refused if it holds anything the kept item lacks.
Use "reviewed" when the user approved archiving it anyway, or when nothing replaces it.
"""
import json
import os
import pathlib
import sys
import time

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import contents, list_items, missing_from, read_items, urls, write

if len(sys.argv) < 2 or sys.argv[1].startswith("-"):
    sys.exit(__doc__)
plan = json.loads(pathlib.Path(sys.argv[1]).read_text())
live = "--apply" in sys.argv[2:]
edits, archive = plan.get("edits", []), plan.get("archive", [])


def fetch(entries):
    return read_items([{"id": i, "vault": {"id": v}} for i, v in {(e["id"], e["vault"]) for e in entries}])


def state(item):
    return item["title"], urls(item), sorted(item.get("tags") or [])


def wanted(item, edit):
    title, links, tags = state(item)
    if "url" in edit:
        links = [edit["url"]] + links[1:]
    return edit.get("title", title), links, sorted(edit.get("tags", tags))


ids = [e["id"] for e in edits + archive]
if len(ids) != len(set(ids)):
    sys.exit("An item appears twice in the plan.")
keeps = [e["keep"] for e in archive if "keep" in e]
if {k["id"] for k in keeps} & {e["id"] for e in archive}:
    sys.exit("The plan archives an item that another entry keeps.")
before = fetch(edits + archive + keeps) if ids else {}

for edit in edits:
    old, new = state(before[edit["id"]]), wanted(before[edit["id"]], edit)
    for name, a, b in zip(("title", "websites", "tags"), old, new):
        if a != b:
            print(f"edit     {old[0]}: {name} {a} -> {b}")
refused = False
for entry in archive:
    item = before[entry["id"]]
    extra = missing_from(item, before[entry["keep"]["id"]]) if "keep" in entry else ["no item to compare with"]
    ok = not extra or entry.get("reviewed") is True
    refused |= not ok
    print(f"{'archive ' if ok else 'REFUSED '} {item['title']}" + (f" ({', '.join(extra)})" if extra else ""))
if refused:
    sys.exit("Stopped: merge or review the refused items first.")
if not live:
    sys.exit("Dry run. Nothing was changed.")

folder = pathlib.Path("~/.local/state/1password-cleanup").expanduser()
folder.mkdir(parents=True, exist_ok=True, mode=0o700)
log = folder / time.strftime("undo-%Y%m%d-%H%M%S.json")
with os.fdopen(os.open(log, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "w") as f:
    json.dump([{"id": i, "vault": x["vault"]["id"], "title": x["title"], "urls": urls(x), "tags": x.get("tags") or [],
                "archived": i in {e["id"] for e in archive}} for i, x in before.items()], f, indent=1)
print(f"Undo log: {log}")


def check(batch):
    after = fetch(batch)
    wrong = [before[e["id"]]["title"] for e in batch
             if state(after[e["id"]]) != wanted(before[e["id"]], e)
             or contents(after[e["id"]]) != contents(before[e["id"]])]
    if wrong:
        sys.exit(f"Stopped, not as expected: {wrong}")


for n, edit in enumerate(edits):
    flags = []
    if "title" in edit:
        flags += ["--title", edit["title"]]
    if "url" in edit:
        flags += ["--url", edit["url"]]
    if "tags" in edit:
        flags += ["--tags", ",".join(edit["tags"])]
    result = write("item", "edit", edit["id"], "--vault", edit["vault"], *flags, "--format", "json")
    if result.returncode:
        sys.exit(f"Stopped at {before[edit['id']]['title']}: {result.stderr.strip()[:200]}")
    if n == 0:
        check([edit])
if edits:
    check(edits)
for entry in archive:
    result = write("item", "delete", entry["id"], "--vault", entry["vault"], "--archive")
    if result.returncode:
        sys.exit(f"Stopped at {before[entry['id']]['title']}: {result.stderr.strip()[:200]}")
active = {i["id"] for v in {e["vault"] for e in archive} for i in list_items(v)}
left = [before[e["id"]]["title"] for e in archive if e["id"] in active]
if left:
    sys.exit(f"Still active: {left}")
print(f"Done and checked: {len(edits)} edited, {len(archive)} archived.")
