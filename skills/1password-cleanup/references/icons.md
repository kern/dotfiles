# Icons

The `op` CLI can't read or set icons. Finding them uses a trick; setting them takes the app.

## 1. Find logins with the default icon

1Password's app gets its icons by hostname from a public server:

```
https://c.1password.com/richicons/images/login/120/<host>.png
```

An image means the login has an icon. A 403 or 404 means it shows the default one. `icons.py` checks every login this way, and first tests a site that has an icon and one that can't.

- The match is on the exact host. `login.example.com` can have none while `example.com` does. If the shorter address is also correct for signing in, changing the website fixes the icon with no image needed.
- Custom icons can't be seen from here. Skip logins whose icon was already set by hand, and note them in `local.md`.

## 2. Collect images

```sh
S=~/.claude/skills/1password-cleanup/scripts
python3 -I $S/icons.py --vault <id> --collect <folder>
mkdir -p <folder>/final && swift $S/fit.swift <folder>/raw <folder>/final
```

- `icons.py` keeps the largest square image from 1Password, the site and the App Store. It takes an App Store icon only when the developer's website is the login's site, because lookalike apps copy names.
- Anything under about 128 px looks soft. For those, the script lists the site's header logos. Save a good one into `raw/` (SVG is best). `fit.swift` centers wide logos on white.
- Still nothing? Check the company's main site if the login is on a subdomain or store, and its support or store pages. Image addresses often carry a size (`-150x150`, `rs=w:180`, `s=2`), so try larger ones.
- `icons.py` only covers logins. For wallets and other items with no website, look up the official site or App Store listing by hand. For a closed project, try its GitHub organization or repo, and check it isn't another project with the same name.
- 1Password's own icon can also be faint or tiny. Look through the list in the app and replace those too.
- For sites that block `curl`, use Chrome if the user allows it. Don't sign in or get past bot checks.
- Some sites draw their logo as inline SVG in the page header. Save that `<svg>` as a file, and narrow its `viewBox` to the symbol if it includes the name.
- Look at every image yourself. Check it is that company's logo, not a stock photo, a parked page's, a parent company's, that of the company hosting the login page, or a framework's default icon. `og:image` is often just a photo.
- A white logo on a transparent background disappears on white. Put it on the brand's dark color instead.
- Show all of them on one local page with numbers, titles and usernames. Set only what the user approves.

## 3. Set them in the app

Use the computer-use skill and ask for access to 1Password. The macOS file picker doesn't work with background control, so this also needs full-screen control. Tell the user it takes over the screen.

For a small vault, open it in the sidebar and click items in its list. That skips search, so it can't land in another vault.

Do one login first with a screenshot after each step, and note where things are. Positions depend on the window, so find them again each session. For each login:

1. Click search, <kbd>⌘A</kbd>, type the title, wait 1 s, press Return, wait 1.5 s.
2. Click **Edit**, wait 1.5 s.
3. Click the icon, wait 1 s, then **Choose new icon…**, wait 2 s.
4. Press <kbd>⇧⌘G</kbd>, wait 1 s, type the image's full path, wait 1.5 s, press Return, wait 1.5 s.
5. Click **Open**, wait 2 s.
6. Click **Save**, wait 2 s.
7. Zoom in on the item's header only. Check the title, vault, username and new icon. Fields further down can show passwords saved as plain text.

Once it works, put about 6 logins in one `computer_batch`, with the zoom after each.

### What goes wrong

| Problem | Fix |
| --- | --- |
| Search picks another item, often one in another vault | For names that match more than one item, search, look, then click the right one before editing |
| A login with no username or password warns on Save | Click Save again. In a batch, always click it twice, near its right edge: once the login is saved, that spot is the gap between **Edit** and **⋮** and does nothing. Check the gap first, since positions vary |
| Several logins share a name | Pick each from the search suggestions. Their order stays the same after a save; the order of the results list doesn't |
| "Discard your changes?" | Keep Editing, then Save |
| A notification covers Save, and the batch stops | Take a screenshot, save, then recheck every login in that batch |
| `op` reports an authorization timeout | Its prompt is hidden while you hold the screen. Release control first. Take the step 4 snapshot before asking for the screen |

## 4. Check

Release full-screen control as soon as the last icon is saved. Compare the logins with a snapshot taken before step 3, using hashes and never saved values. Leave out blank fields: the app drops them when it saves, which looks like a change but isn't. Edit times can also switch between local time and UTC, so compare them as times, to the second.
