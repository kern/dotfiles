#!/bin/bash
# Set up git config
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

link git/gitignore "${HOME}/.gitignore"

# macOS only: Linux devboxes typically provide their own git identity via
# .gitconfig or environment variables.
[[ "$(uname)" == "Darwin" ]] || exit 0

# ~/.gitconfig stays a real file that includes ours, so machine-specific settings
# (signing key, credential helpers) live there and override the shared ones.
target="${HOME}/.gitconfig"
include="${DOTFILES_DIR}/git/gitconfig"

if [[ -L "$target" ]]; then
  rm "$target" # left by older versions of this installer
fi
touch "$target"

if git config --file "$target" --get-all include.path | grep -qE '(^|/)\.dotfiles/git/gitconfig$'; then
  echo "gitconfig already included."
else
  # The include goes first so that existing settings still win.
  existing="$(cat "$target")"
  printf '[include]\n\tpath = %s\n%s\n' "$include" "$existing" >"$target"
  echo "Included gitconfig from ${target}"
fi
