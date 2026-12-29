#!/bin/bash
# Symlink terminal app configs
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

link ghostty "${HOME}/.config/ghostty"
link kitty "${HOME}/.config/kitty"
link alacritty/alacritty.yml "${HOME}/.config/alacritty/alacritty.yml"
link alacritty/base16-monokai.yml "${HOME}/.config/alacritty/base16-monokai.yml"
link other/hushlogin "${HOME}/.hushlogin"
