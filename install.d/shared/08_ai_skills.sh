#!/bin/bash
# Link this repo's skills into Claude Code and Codex
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

for skill in "${DOTFILES_DIR}"/skills/*/; do
  name="$(basename "$skill")"
  link "skills/${name}" "${HOME}/.claude/skills/${name}"
  link "skills/${name}" "${HOME}/.agents/skills/${name}"
done
