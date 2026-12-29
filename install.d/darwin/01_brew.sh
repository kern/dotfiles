#!/bin/bash
# Install Homebrew packages
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

if ! command -v brew &>/dev/null; then
  echo "Homebrew not found, skipping."
  exit 0
fi

brew bundle --no-upgrade --file="${DOTFILES_DIR}/Brewfile"
