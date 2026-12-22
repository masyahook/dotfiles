#!/usr/bin/env bash
# One-shot setup for a fresh Mac: apps (Brewfile), Claude Code, config (install.sh), keyboard (macos.sh).
# Safe to re-run: installed apps and unchanged config files are skipped.
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

log() { printf '\033[1;34m==>\033[0m %s\n' "$1"; }

if ! command -v brew >/dev/null 2>&1; then
	log "Installing Homebrew"
	/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi
eval "$(/opt/homebrew/bin/brew shellenv)"
grep -q 'brew shellenv' ~/.zprofile 2>/dev/null ||
	echo 'eval "$(/opt/homebrew/bin/brew shellenv)"' >>~/.zprofile

log "Installing apps and tools from the Brewfile"
brew bundle --file="$REPO_DIR/Brewfile"

if ! command -v claude >/dev/null 2>&1; then
	log "Installing Claude Code"
	curl -fsSL https://claude.ai/install.sh | bash
fi

log "Applying shell, editor, Claude and iTerm config (install.sh)"
"$REPO_DIR/install.sh"

log "Applying macOS keyboard shortcuts and settings (macos.sh)"
"$REPO_DIR/macos.sh"

log "Automic Vault: guided setup of app-only settings"
"$REPO_DIR/automic-vault/setup.sh"

log "Insomnia: keep-awake menu bar app (GitHub release, asks for your password)"
"$REPO_DIR/insomnia/install.sh"

log "firstmate: clone + helper tools (treehouse, no-mistakes, *-axi)"
"$REPO_DIR/firstmate/install.sh"

cat <<'EOF'

==> Done. Manual steps left:
  1. Open the new-mac-bundle DMG and run: bash /Volumes/new-mac-bundle/restore.sh
     (use `bash`: macOS kills scripts started directly from a DMG). Eject older bundles first.
  2. Log in: Telegram, WhatsApp, Notion, Claude, Google Drive, Spotify, Zoom, NordVPN.
  3. Log in to Claude Code: run `claude` once (config lives in ~/.claude).
  4. Grant permissions when asked: Raycast (Accessibility), OpenSuperWhisper (Microphone).
  5. FNMT configurator (no brew package): https://www.sede.fnmt.gob.es/descargas
  6. Open a new terminal (or run `exec zsh`) to load the new shell config.
EOF
