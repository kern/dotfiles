#!/bin/bash
# Dotfiles installer — runs shared scripts, then platform-specific ones.
# Usage: install.sh [--devbox]
set -euo pipefail

DOTFILES_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
OS="$(uname)"
export DOTFILES_MODE="default"
failed=()

for arg in "$@"; do
  case "$arg" in
    --devbox) DOTFILES_MODE="devbox" ;;
  esac
done

# Everything is linked through ~/.dotfiles, so make sure it points at this checkout.
if [[ ! -e "${HOME}/.dotfiles" ]]; then
  ln -sfn "$DOTFILES_DIR" "${HOME}/.dotfiles"
elif [[ ! "${HOME}/.dotfiles" -ef "$DOTFILES_DIR" ]]; then
  echo "~/.dotfiles is a different checkout than ${DOTFILES_DIR}. Move it and try again." >&2
  exit 1
fi

# Runs every script in a directory. One failure doesn't stop the rest.
run_scripts() {
  local dir="$1"
  for script in "${dir}"/*.sh; do
    [[ -f "$script" ]] || continue
    echo "── $(basename "$script") ──"
    bash "$script" || failed+=("$(basename "$script")")
  done
}

echo "=== Shared ==="
run_scripts "${DOTFILES_DIR}/install.d/shared"

case "$OS" in
  Darwin)
    echo ""
    echo "=== macOS ==="
    run_scripts "${DOTFILES_DIR}/install.d/darwin"
    ;;
  Linux)
    echo ""
    echo "=== Linux ==="
    run_scripts "${DOTFILES_DIR}/install.d/linux"
    ;;
  *)
    echo "Unknown OS: $OS — skipping platform scripts."
    ;;
esac

echo ""
if (( ${#failed[@]} > 0 )); then
  echo "Finished with failures: ${failed[*]}" >&2
  exit 1
fi
echo "Dotfiles install complete. (mode: ${DOTFILES_MODE})"
