#!/usr/bin/env bash
# Entry point for a new (or already set up) Mac. Safe to re-run: each step is skipped when done,
# and the dotfiles repo is updated with `git pull`, so re-running installs only what's new.
# Usage: /bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/masyahook/dotfiles/main/bootstrap.sh)"
set -euo pipefail

DOTFILES="$HOME/Developer/dotfiles"

if ! command -v brew >/dev/null 2>&1 && [ ! -x /opt/homebrew/bin/brew ]; then
	/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
fi
eval "$(/opt/homebrew/bin/brew shellenv)"

command -v gh >/dev/null 2>&1 || brew install gh
gh auth status >/dev/null 2>&1 || gh auth login --web --git-protocol https
gh auth setup-git

if [ -d "$DOTFILES/.git" ]; then
	echo "==> Updating $DOTFILES"
	git -C "$DOTFILES" pull --ff-only
else
	mkdir -p "$(dirname "$DOTFILES")"
	gh repo clone masyahook/dotfiles "$DOTFILES"
fi

exec "$DOTFILES/new-mac.sh"
