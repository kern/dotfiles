<p align="center">
  <a href="https://github.com/kern"><img src="docs/avatar.png" width="96" alt="Alex Kern"></a>
</p>

<h1 align="center">@kern's dotfiles</h1>

<p align="center"><strong>WHAT THE HACK!</strong></p>

<p align="center">
  <a href="ghostty/config">Ghostty</a> ·
  <a href="tmux/tmux.conf">tmux</a> ·
  <a href="zsh/zshrc">zsh</a> ·
  <a href="nvim">Neovim</a> ·
  <a href="git/gitconfig">git</a>
</p>

One command sets up a new Mac: terminal, editor, shell, apps and system settings. The shell, tmux and Neovim configs also work on remote Linux machines.

## Install

On a Mac, install [Homebrew](https://brew.sh) first. Without it, the packages and apps are skipped.

```sh
git clone https://github.com/kern/dotfiles.git ~/.dotfiles
cd ~/.dotfiles
make
```

Then [set this machine's signing key](#machine-specific-settings), and log out and back in for the keyboard settings.

For the [menu bar apps](#menu-bar-apps), also run `make install/apps`.

On a remote Linux machine, use `make install/devbox` instead. It installs a tmux config that nests inside a local session. The Linux tools are installed with `apt`.

`make` is safe to run again:

- Real files it would replace are renamed to `<name>.backup.<timestamp>`.
- `~/.gitconfig` keeps its contents and gains an include.
- If a step fails, the rest still run and the failures are listed at the end.

> [!WARNING]
> On a new Mac, this sets Claude Code and Codex to run **without permission checks**. They can run any command and change any file without asking. To keep the normal checks, delete [`07_ai_tools.sh`](install.d/shared/07_ai_tools.sh) before running `make`. Existing Claude Code and Codex settings are left alone.

## What's included

| Source | Sets up | Where |
| --- | --- | --- |
| [`zsh/zshrc`](zsh/zshrc) | `~/.zshrc` | macOS, Linux |
| [`nvim/`](nvim) | `~/.config/nvim` | macOS, Linux |
| [`tmux/`](tmux) | `~/.tmux.conf` | macOS, Linux |
| [`git/gitignore`](git/gitignore) | `~/.gitignore` | macOS, Linux |
| [`git/gitconfig`](git/gitconfig) | Included from `~/.gitconfig` | macOS |
| [`ghostty/`](ghostty) | `~/.config/ghostty` | macOS |
| [`Brewfile`](Brewfile) | Command-line tools and apps | macOS |
| [`install.d/shared/07_ai_tools.sh`](install.d/shared/07_ai_tools.sh) | Claude Code and Codex, without the first-run setup screens | macOS, Linux |
| [`skills/`](skills) | Skills for Claude Code and Codex, such as cleaning up 1Password | macOS, Linux |
| [`scripts/macos-defaults.sh`](scripts/macos-defaults.sh) | System settings | macOS |

To run one piece by itself, call its script in [`install.d`](install.d):

```sh
bash ~/.dotfiles/install.d/shared/04_tmux.sh
```

## Cheat sheet

### Ghostty and tmux

The tmux prefix is <kbd>Ctrl</kbd>+<kbd>A</kbd> locally and <kbd>Ctrl</kbd>+<kbd>B</kbd> on a devbox. Ghostty sends the local prefix for you, so tmux works like native tabs and splits:

| Key | Action |
| --- | --- |
| <kbd>⌘</kbd> <kbd>T</kbd> | New window |
| <kbd>⌘</kbd> <kbd>D</kbd> | Split right |
| <kbd>⌘</kbd> <kbd>⇧</kbd> <kbd>D</kbd> | Split down |
| <kbd>⌘</kbd> <kbd>W</kbd> | Close pane, without asking |
| <kbd>⌘</kbd> <kbd>[</kbd> / <kbd>]</kbd> | Previous / next window |
| <kbd>Ctrl</kbd> <kbd>H</kbd> <kbd>J</kbd> <kbd>K</kbd> <kbd>L</kbd> | Move between tmux panes and Neovim splits |

### Shell

| Command | Action |
| --- | --- |
| `v [path]` | Open Neovim, in the current folder by default |
| `l` | List files with `eza` |
| `cd <name>` | Jump to a folder you've visited, using `zoxide` |
| `gs` `gb` `gc` | Git status, branches, commit all |
| `gco` `gcob` | Switch branch, create branch |
| `gp` `gpf` | Push this branch, force-push it with a lease |
| `irebase [upstream]` | Interactive rebase |
| `fastrebase [upstream]` | Squash the branch into one commit, then rebase |
| `c` | Claude Code **without permission prompts** |
| `vdot` | Edit these dotfiles |

Both rebase commands use the remote's default branch unless you name another. They save a backup branch under `kern/backups/` first, and offer to stash uncommitted changes.

### Neovim

Built on [LazyVim](https://www.lazyvim.org), with the Catppuccin Macchiato theme. The leader key is <kbd>,</kbd>.

| Key | Action |
| --- | --- |
| <kbd>J</kbd> <kbd>K</kbd> | Leave insert mode |
| <kbd>;</kbd> | Start a command (swapped with <kbd>:</kbd>) |
| <kbd>Space</kbd> | Find a file in the git repo |
| <kbd>,</kbd> <kbd>,</kbd> | Open the file tree |
| <kbd>,</kbd> <kbd>O</kbd> | Show the current folder in Finder |

## Menu bar apps

Four small apps made for my home desk setup. They look and work alike: click the icon to switch, right-click for settings.

| | App | What it does |
| --- | --- | --- |
| <img src="https://raw.githubusercontent.com/kern/awake/main/docs/icon.png" width="40" alt=""> | [Awake](https://github.com/kern/awake) | Keeps the MacBook running, even with the lid closed |
| <img src="https://raw.githubusercontent.com/kern/alight/main/docs/icon.png" width="40" alt=""> | [Alight](https://github.com/kern/alight) | Turns Elgato lights on when the camera does |
| <img src="https://raw.githubusercontent.com/kern/abuzz/main/docs/icon.png" width="40" alt=""> | [Abuzz](https://github.com/kern/abuzz) | Keeps the speakers from falling asleep |
| <img src="https://raw.githubusercontent.com/kern/assort/main/docs/icon.png" width="40" alt=""> | [Assort](https://github.com/kern/assort) | Sorts the Desktop, Downloads and screenshots into topic folders, using Claude Code or Codex |

To install all four, or update them later:

```sh
make install/apps
```

This builds each app from its repo, which it clones into `~/Projects` if it isn't there already. It needs the Xcode Command Line Tools (`xcode-select --install`). `make` alone doesn't install the apps.

## Machine-specific settings

Keep anything that belongs to one machine out of this repo:

- **zsh:** use `~/.zshrc.local`, which loads last.
- **git:** use `~/.gitconfig`, below the include. Its settings override the shared ones.

Commits are signed, and each Mac has its own key:

```sh
git config --global user.signingkey <key id>
```

## License

[Apache License 2.0](LICENSE). [`zsh/git-prompt.zsh`](zsh/git-prompt.zsh) is by Wolfgang Popp and keeps its own MIT license.
