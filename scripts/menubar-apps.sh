#!/bin/bash
# Installs or updates my menu bar apps, building each from its repo in ~/Projects.
# Usage: menubar-apps.sh [awake] [alight] [abuzz] [assort]   (all four by default)
# Set PROJECTS_DIR to keep the repos somewhere else.
set -uo pipefail

PROJECTS_DIR="${PROJECTS_DIR:-${HOME}/Projects}"
APPLICATIONS_DIR="${APPLICATIONS_DIR:-/Applications}" # changed only by tests
failed=()

if [[ "$(uname)" != "Darwin" ]]; then
  echo "The menu bar apps need macOS." >&2
  exit 1
fi
if ! xcode-select -p >/dev/null 2>&1; then
  echo "Install the Xcode Command Line Tools first: xcode-select --install" >&2
  exit 1
fi

install_app() {
  local repo="$1" name="$2" dir="${PROJECTS_DIR}/$1"
  if [[ ! -e "$dir" ]]; then
    mkdir -p "$PROJECTS_DIR"
    git clone --quiet "https://github.com/kern/${repo}.git" "$dir" || return 1
  elif [[ "$(git -C "$dir" branch --show-current)" == "main" && -z "$(git -C "$dir" status --porcelain)" ]]; then
    git -C "$dir" pull --quiet --ff-only || echo "Couldn't update ${dir}, so building it as it is."
  else
    echo "${dir} has work in progress, so building it as it is."
  fi

  make -C "$dir" >/dev/null || return 1
  # Installing restarts the app, so don't do it for nothing.
  local binary="Contents/MacOS/${name}"
  if cmp -s "${dir}/build/${name}.app/${binary}" "${APPLICATIONS_DIR}/${name}.app/${binary}"; then
    echo "${name} is up to date."
    return
  fi
  make -C "$dir" install >/dev/null || return 1
  echo "Installed ${name}."
}

(( $# > 0 )) || set -- awake alight abuzz assort
for app in "$@"; do
  echo "── ${app} ──"
  case "$app" in
    awake) name=Awake ;;
    alight) name=Alight ;;
    abuzz) name=Abuzz ;;
    assort) name=Assort ;;
    *) echo "Unknown app: ${app}" >&2; failed+=("$app"); continue ;;
  esac
  install_app "$app" "$name" || failed+=("$app")
done

if (( ${#failed[@]} > 0 )); then
  echo "Failed: ${failed[*]}" >&2
  exit 1
fi
