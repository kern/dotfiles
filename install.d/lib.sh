# Shared helpers, sourced by the install scripts.
DOTFILES_DIR="${HOME}/.dotfiles"

# link <path in repo> <destination>
# Symlinks a config into place, backing up any real file or directory already there.
link() {
  local source="${DOTFILES_DIR}/$1" target="$2"
  mkdir -p "$(dirname "$target")"
  if [[ -e "$target" && ! -L "$target" ]]; then
    local backup
    backup="${target}.backup.$(date +%Y%m%d%H%M%S)"
    mv "$target" "$backup"
    echo "Backed up ${target} to ${backup}"
  fi
  ln -sfn "$source" "$target"
  echo "Linked ${target}"
}
