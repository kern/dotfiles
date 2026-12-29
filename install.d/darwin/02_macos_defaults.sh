#!/bin/bash
# Apply macOS system defaults
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

bash "${DOTFILES_DIR}/scripts/macos-defaults.sh"
