#!/bin/bash
# Symlink tmux config
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

# --devbox mode: tmux-devbox.conf (C-b prefix, inner session, true color)
# default mode:  tmux.conf (C-a prefix, local session)
if [[ "${DOTFILES_MODE:-default}" == "devbox" ]]; then
  link tmux/tmux-devbox.conf "${HOME}/.tmux.conf"
else
  link tmux/tmux.conf "${HOME}/.tmux.conf"
fi

# Reload if tmux is running
if command -v tmux &>/dev/null && tmux info &>/dev/null; then
  tmux source-file "${HOME}/.tmux.conf" 2>/dev/null || true
fi
