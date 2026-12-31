"""Find logins that show 1Password's default icon, and collect images for them.

icons.py --vault ID [--collect FOLDER] [--favicon-services]

Without --collect it only lists them. With it, images are saved as FOLDER/raw/N-title.png,
with FOLDER/list.json. When nothing sharp turns up, the site's header logos are listed to try by hand.
Hostnames go to 1Password's icon server and the sites themselves, and titles to Apple's App Store search.
--favicon-services also asks Google and DuckDuckGo, so it shares hostnames with them.
"""
import argparse
import html
import json
import pathlib
import re
import subprocess
import sys
import tempfile
from concurrent.futures import ThreadPoolExecutor
from urllib.parse import urlencode, urljoin, urlsplit

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from common import list_items

RICH = "https://c.1password.com/richicons/images/login/120/{}.png"
AGENT = ("Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
         "(KHTML, like Gecko) Version/17.0 Safari/605.1.15")


def get(url):
    """Body, status and final address."""
    out = subprocess.run(
        ["curl", "-sL", "--compressed", "--connect-timeout", "5", "--max-time", "9", "--max-filesize", "5000000",
         "--proto", "=https,http", "--proto-redir", "=https,http", "-A", AGENT,
         "-w", "\n@@%{http_code} %{url_effective}", "--", url], capture_output=True).stdout
    body, _, tail = out.rpartition(b"\n@@")
    status, _, final = tail.decode("utf8", "replace").partition(" ")
    return body, status, final or url


def is_image(body):
    return body[:4] in (b"\x89PNG", b"\x00\x00\x01\x00", b"RIFF") or body[:3] == b"\xff\xd8\xff"


def has_icon(host):
    """True or False, or None when the server didn't answer."""
    for _ in range(3):
        body, status, _ = get(RICH.format(host))
        if status == "200":
            return is_image(body)
        if status in ("403", "404"):
            return False
    return None


def primary_host(item):
    links = sorted(item.get("urls") or [], key=lambda u: not u.get("primary"))
    href = links[0]["href"] if links else ""
    parts = urlsplit(href if "://" in href else "https://" + href)
    return (parts.hostname or "").lower() if parts.scheme in ("http", "https") else ""


def size(path):
    out = subprocess.run(["sips", "-g", "pixelWidth", "-g", "pixelHeight", str(path)],
                         capture_output=True, text=True).stdout
    found = re.findall(r"pixel\w+: (\d+)", out)
    return tuple(map(int, found)) if len(found) == 2 else (0, 0)


def base_host(host):
    parts = host.split(".")
    short = len(parts) > 2 and len(parts[-1]) == 2 and parts[-2] in ("co", "com", "org", "net", "ac", "gov")
    return ".".join(parts[-3 if short else -2:])


def app_store(title, host):
    """Icons of apps whose developer website is this site. A matching name alone proves nothing."""
    query = urlencode({"term": title.split(" / ")[0], "entity": "software", "country": "us", "limit": 8})
    try:
        apps = json.loads(get(f"https://itunes.apple.com/search?{query}")[0])["results"]
    except (ValueError, KeyError):
        return []
    return [a["artworkUrl512"] for a in apps if a.get("artworkUrl512")
            and base_host(urlsplit(a.get("sellerUrl") or "").hostname or "") == base_host(host)]


def header_logos(host):
    """Addresses of images that call themselves a logo. These need a person to look at them."""
    found = []
    for site in dict.fromkeys([host, "www." + base_host(host)]):
        body, _, final = get(f"https://{site}")
        for tag in re.findall(r"<img[^>]+>", body.decode("utf8", "replace")):
            source = re.search(r'src=["\']?([^"\'\s>]+)', tag)
            if source and "logo" in tag.lower() and not source[1].startswith("data:"):
                found.append(urljoin(final, html.unescape(source[1])))
    return list(dict.fromkeys(found))[:5]


def candidates(title, host, services):
    yield from app_store(title, host)
    base = base_host(host)
    for name in dict.fromkeys([host, base]):
        yield RICH.format(name)
        site = name if name.count(".") > 1 else "www." + name
        body, _, final = get(f"https://{site}")
        for tag in re.findall(r"<link[^>]+>", body.decode("utf8", "replace")):
            href = re.search(r'href=["\']?([^"\'\s>]+)', tag)
            if not href or not re.search(r'rel=["\']?[^"\'>]*(icon|manifest)', tag, re.I):
                continue
            url = urljoin(final, html.unescape(href[1]))
            if "manifest" in tag.lower():
                try:
                    for icon in json.loads(get(url)[0]).get("icons", [])[-3:]:
                        yield urljoin(url, icon["src"])
                except (ValueError, KeyError, AttributeError, TypeError):
                    pass
            else:
                yield url
        yield f"https://{site}/apple-touch-icon.png"
        if services:
            yield f"https://www.google.com/s2/favicons?domain={name}&sz=256"
            yield f"https://icons.duckduckgo.com/ip3/{name}.ico"


def collect(job):
    number, entry, folder, services = job
    best = (0, None)
    with tempfile.TemporaryDirectory() as temporary:
        for n, url in enumerate(list(dict.fromkeys(candidates(entry["title"], entry["host"], services)))[:22]):
            if urlsplit(url).scheme not in ("http", "https"):
                continue
            body, status, _ = get(url)
            if status != "200" or not is_image(body):
                continue
            path = pathlib.Path(temporary, str(n))
            path.write_bytes(body)
            width, height = size(path)
            square = width > 16 and abs(width - height) <= max(2, width * 0.06)
            if square and min(width, height, 256) > best[0]:
                best = (min(width, height, 256), path)
        entry.update(number=number, size=best[0])
        if best[1]:
            slug = re.sub(r"\W+", "-", entry["title"].lower()).strip("-")
            entry["file"] = f"{number}-{slug}.png"
            subprocess.run(["sips", "-s", "format", "png", "-Z", str(best[0]), str(best[1]),
                            "--out", str(folder / entry["file"])], capture_output=True)
    if best[0] < 128:
        entry["logos"] = header_logos(entry["host"])
    return entry


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--vault", required=True)
    parser.add_argument("--collect", type=pathlib.Path)
    parser.add_argument("--favicon-services", action="store_true")
    args = parser.parse_args()

    # Known answers first: a change on 1Password's side would make every result wrong.
    if has_icon("github.com") is not True or has_icon("no-such-site-48213.example") is not False:
        sys.exit("The icon server isn't answering as expected, so nothing can be concluded.")
    logins = [(i, primary_host(i)) for i in list_items(args.vault) if i["category"] == "LOGIN"]
    logins = [(i, h) for i, h in logins if h]
    hosts = sorted({h for _, h in logins})
    with ThreadPoolExecutor(16) as pool:
        found = dict(zip(hosts, pool.map(has_icon, hosts)))
    missing = [{"id": i["id"], "title": i["title"], "user": i.get("additional_information") or "", "host": h}
               for i, h in sorted(logins, key=lambda x: x[0]["title"].lower()) if found[h] is False]
    print(f"{len(logins)} logins with a website, {len(missing)} without an icon")
    unknown = [h for h in hosts if found[h] is None]
    if unknown:
        print("No answer for:", ", ".join(unknown))
    if args.collect:
        raw = args.collect / "raw"
        raw.mkdir(parents=True, exist_ok=True)
        jobs = [(n, e, raw, args.favicon_services) for n, e in enumerate(missing, 1)]
        with ThreadPoolExecutor(16) as pool:
            missing = list(pool.map(collect, jobs))
        (args.collect / "list.json").write_text(json.dumps(missing, indent=1))
    for e in missing:
        note = "" if not args.collect else f" | {e['size']} px" if e["size"] else " | no image"
        print(f"{e['title']} | {e['user']} | {e['host']}{note}")
        for logo in e.get("logos", []):
            print(f"  - logo to try: {logo}")
