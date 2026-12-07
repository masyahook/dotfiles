#!/usr/bin/env bash
# Guided Automic Vault setup: walks through the app-only steps (they can't be scripted).
# This file is also the record of my Automic Vault preferences; edit the steps below to change them.
# Adding secrets stays manual, and no secret names live in this repo.
set -euo pipefail

DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
AV_BIN="/Applications/Automic Vault.app/Contents/MacOS"
TOTAL=5
n=0

step() {
	n=$((n + 1))
	printf '\n\033[1;34m── Automic Vault setup (%d/%d): %s\033[0m\n' "$n" "$TOTAL" "$1"
	shift
	printf '  %s\n' "$@"
	read -rp "  Press Enter when done… " _ </dev/tty
}

[ -x "$AV_BIN/av" ] || { echo "Automic Vault not installed: brew bundle --file=$DIR/../Brewfile" >&2; exit 1; }
export PATH="$PATH:$AV_BIN"

step "Open the app" \
	"Run: open -a 'Automic Vault'   (it lives in the menu bar)" \
	"Sign in to iCloud with iCloud Keychain on, so synced secrets can arrive."

step "Approval method" \
	"Settings → turn ON Touch ID Approval." \
	"Optional: iPhone Approval (same iCloud account)."

step "Verified Launchers and Access Levels" \
	"Default for unknown launchers: Approval required." \
	"  • iTerm2        → Write Access" \
	"  • Claude Code   → Read Only   (ask for 10-min write grants per task)" \
	"  • OpenClaw      → Read Only" \
	"Grant Secret Name Access (for av list) to iTerm2."

step "Harden CLI tools" \
	"Run: av scan" \
	"Then for each tool it flags, e.g.: av harden gh && av doctor gh" \
	"After av harden gh, point Git at the signed gh by full path (a bare 'gh' is flagged):" \
	"  for h in github.com gist.github.com; do git config --global --replace-all credential.https://\$h.helper '!/opt/homebrew/opt/gh-cli/bin/gh auth git-credential' '^!gh '; done"

step "Secrets (manual)" \
	"NEW Mac: wait a few minutes for iCloud Keychain to deliver synced secrets, then check: av list" \
	"Add one by hand:      av save NAME   (or --project-directory=PATH for a per-folder value)" \
	"Copy a whole .env:    $DIR/import-env.sh FILE [PROJECT_DIR]   (the file is not changed)" \
	"To reach other Macs, turn ON iCloud sync for each secret in the app."
