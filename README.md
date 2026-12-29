# @kern's dotfiles

**WHAT THE HACK!**

## Install

```sh
git clone https://github.com/kern/dotfiles.git ~/.dotfiles
cd ~/.dotfiles
make
```

`make` runs `install.sh`, which is safe to run again. Real files it would replace are first renamed to `<name>.backup.<timestamp>`. If one step fails, the rest still run and the failures are listed at the end.

On a remote Linux machine, run `make install/devbox` to use a tmux config that nests inside a local session.

## What's included

| Path | Installs to |
| --- | --- |
| `nvim/` | `~/.config/nvim` |
| `ghostty/` | `~/.config/ghostty` (macOS) |
| `zsh/zshrc` | `~/.zshrc` |
| `tmux/tmux.conf` | `~/.tmux.conf` |
| `git/gitignore` | `~/.gitignore` |
| `git/gitconfig` | Included from `~/.gitconfig` (macOS) |
| `other/hushlogin` | `~/.hushlogin` (macOS) |
| `Brewfile` | Homebrew packages and apps (macOS) |
| `scripts/macos-defaults.sh` | macOS system settings |

## Machine-specific settings

- **zsh:** put them in `~/.zshrc.local`.
- **git:** put them in `~/.gitconfig`, below the include. They override the shared config.

Commits are signed, and each Mac has its own key. Set it once per machine:

```sh
git config --global user.signingkey <key id>
```

## License

Released under the [MIT License](LICENSE).
