#!/usr/bin/env bash
# Installs firstmate (https://github.com/kunchenguid/firstmate): clones it to ~/Developer/firstmate
# and installs the helper tools it needs to run its crew in herdr. Safe to re-run.
# The `firstmate` alias in zsh/.zshrc starts it.
set -euo pipefail

FM_DIR="$HOME/Developer/firstmate"

log() { printf '\033[1;34m==>\033[0m %s\n' "$1"; }

export PATH="$HOME/.local/bin:$PATH"

for tool in git gh jq node npm herdr; do
	command -v "$tool" >/dev/null 2>&1 || {
		echo "Missing '$tool': install it first (Brewfile has it; run install.sh)." >&2
		exit 1
	}
done

if [ -d "$FM_DIR/.git" ]; then
	log "Updating firstmate"
	git -C "$FM_DIR" pull --ff-only
else
	log "Cloning firstmate to $FM_DIR"
	git clone https://github.com/kunchenguid/firstmate "$FM_DIR"
fi

# Each tool is installed only if missing; upgrade later with `<tool> update` (or /updatefirstmate).
if ! command -v treehouse >/dev/null 2>&1; then
	log "Installing treehouse (one git worktree per crew task)"
	curl -fsSL https://kunchenguid.github.io/treehouse/install.sh | sh
fi

if ! command -v no-mistakes >/dev/null 2>&1; then
	log "Installing no-mistakes (validation pipeline)"
	curl -fsSL https://raw.githubusercontent.com/kunchenguid/no-mistakes/main/docs/install.sh | sh
fi

for tool in gh-axi chrome-devtools-axi lavish-axi; do
	if ! command -v "$tool" >/dev/null 2>&1; then
		log "Installing $tool"
		npm install -g "$tool"
		"$tool" setup hooks
	fi
done

for tool in tasks-axi quota-axi; do
	command -v "$tool" >/dev/null 2>&1 || {
		log "Installing $tool"
		npm install -g "$tool"
	}
done

# Run crew windows in herdr even when firstmate is started outside a herdr pane.
mkdir -p "$FM_DIR/config"
[ -s "$FM_DIR/config/backend" ] || echo herdr >"$FM_DIR/config/backend"

log "firstmate ready. Run: firstmate"
