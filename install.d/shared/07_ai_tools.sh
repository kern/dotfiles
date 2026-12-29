#!/bin/bash
# Install Claude Code and Codex, and skip their first-run setup screens
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

export PATH="${HOME}/.local/bin:${PATH}"

# Both installers put the command in ~/.local/bin.
if ! command -v claude &>/dev/null; then
  curl -fsSL https://claude.ai/install.sh | bash
fi
if ! command -v codex &>/dev/null; then
  curl -fsSL https://chatgpt.com/codex/install.sh | CODEX_NON_INTERACTIVE=true sh
fi

# Claude Code: mark the welcome screens as done and pick a theme that follows the
# terminal. Existing settings are never changed.
python3 - <<'PY'
import json, os, tempfile

def add_missing(path, defaults):
    path = os.path.realpath(os.path.expanduser(path))
    settings = {}
    if os.path.exists(path) and os.path.getsize(path):
        with open(path) as f:
            settings = json.load(f)
    missing = {k: v for k, v in defaults.items() if k not in settings}
    if not missing:
        return
    settings.update(missing)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    fd, temporary = tempfile.mkstemp(dir=os.path.dirname(path))
    with os.fdopen(fd, "w") as f:
        json.dump(settings, f, indent=2)
        f.write("\n")
    os.replace(temporary, path)
    print(f"Set {', '.join(missing)} in {path}")

add_missing("~/.claude.json", {"hasCompletedOnboarding": True})
add_missing("~/.claude/settings.json", {"theme": "auto"})
PY

# Codex: match the terminal theme on a new machine.
if [[ ! -e "${HOME}/.codex/config.toml" ]]; then
  mkdir -p "${HOME}/.codex"
  printf '[tui]\ntheme = "catppuccin-macchiato"\n' >"${HOME}/.codex/config.toml"
  chmod 600 "${HOME}/.codex/config.toml"
  echo "Created ${HOME}/.codex/config.toml"
fi

echo "Claude Code and Codex ready. Sign in by running each one once."
