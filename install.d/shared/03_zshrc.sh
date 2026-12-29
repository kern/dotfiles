#!/bin/bash
# Symlink zshrc
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

link zsh/zshrc "${HOME}/.zshrc"
