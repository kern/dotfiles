#!/bin/bash
# Symlink nvim config
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

link nvim "${HOME}/.config/nvim"
