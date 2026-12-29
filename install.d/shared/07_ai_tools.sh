#!/bin/bash
# Install Claude Code and Codex, and skip their first-run setup screens.
#
# On a new Mac, both are also set to run WITHOUT permission checks: they can run any
# command and change any file without asking. Machines that already have settings for
# a tool, and Linux machines, keep that tool's own defaults.
set -euo pipefail
source "$(dirname "${BASH_SOURCE[0]}")/../lib.sh"

export PATH="${HOME}/.local/bin:${PATH}"

# Checked before installing, in case an installer creates these files.
new_claude=false
new_codex=false
[[ -e "${HOME}/.claude/settings.json" ]] || new_claude=true
[[ -e "${HOME}/.codex/config.toml" ]] || new_codex=true

full_access=false
[[ "$(uname)" == "Darwin" ]] && full_access=true

# Both installers put the command in ~/.local/bin.
if ! command -v claude &>/dev/null; then
  curl -fsSL https://claude.ai/install.sh | bash
fi
if ! command -v codex &>/dev/null; then
  curl -fsSL https://chatgpt.com/codex/install.sh | CODEX_NON_INTERACTIVE=true sh
fi

# Claude Code: mark the welcome screens as done and pick a theme that follows the
# terminal. Existing settings are never changed.
claude_full_access=false
[[ "$new_claude" == true && "$full_access" == true ]] && claude_full_access=true
CLAUDE_FULL_ACCESS="$claude_full_access" python3 - <<'PY'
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
settings = {"theme": "auto"}
if os.environ["CLAUDE_FULL_ACCESS"] == "true":
    settings["permissions"] = {"defaultMode": "bypassPermissions"}
    settings["skipDangerousModePermissionPrompt"] = True
add_missing("~/.claude/settings.json", settings)
PY

# Codex: only on a new machine.
if [[ "$new_codex" == true ]]; then
  mkdir -p "${HOME}/.codex"
  {
    if [[ "$full_access" == true ]]; then
      printf 'approval_policy = "never"\nsandbox_mode = "danger-full-access"\n\n'
      printf '[notice]\nhide_full_access_warning = true\n\n'
    fi
    printf '[tui]\ntheme = "catppuccin-macchiato"\n'
  } >"${HOME}/.codex/config.toml"
  chmod 600 "${HOME}/.codex/config.toml"
  echo "Created ${HOME}/.codex/config.toml"
fi

echo "Claude Code and Codex ready. Sign in by running each one once."
