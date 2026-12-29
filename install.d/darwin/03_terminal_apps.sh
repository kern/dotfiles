#!/bin/bash
# Symlink terminal app configs
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

link ghostty "${HOME}/.config/ghostty"

# Remove links left by configs this repo no longer includes.
for old in kitty alacritty/alacritty.yml alacritty/base16-monokai.yml; do
  target="${HOME}/.config/${old}"
  if [[ -L "$target" && "$(readlink "$target")" == */.dotfiles/* ]]; then
    rm "$target"
    echo "Removed old link ${target}"
  fi
done
rmdir "${HOME}/.config/alacritty" 2>/dev/null || true

link other/hushlogin "${HOME}/.hushlogin"
