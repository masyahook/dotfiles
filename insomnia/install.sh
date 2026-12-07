#!/usr/bin/env bash
# Installs Insomnia (https://github.com/krishhgg/Insomnia), a menu bar app that keeps the Mac
# awake with the lid closed. Verifies the release checksum and build attestation first.
# Asks for your password once (Insomnia's installer adds a narrow sudoers rule for pmset).
# To upgrade: bump VERSION, SHA256 and COMMIT from the release notes.
set -euo pipefail

VERSION="0.2.0"
SHA256="a497c330a790fe0ab290f73212bc986c0b373483445ea282a88c0990ead843e8"
COMMIT="7b0044960446a3e280c682eed57a3ef53f86e6ff"
REPO="krishhgg/Insomnia"
ZIP="Insomnia-$VERSION-macos.zip"
APP="$HOME/Applications/Insomnia.app"

installed="$(defaults read "$APP/Contents/Info" CFBundleShortVersionString 2>/dev/null || true)"
if [ "$installed" = "$VERSION" ]; then
	echo "Insomnia $VERSION already installed"
	exit 0
fi

work="$(mktemp -d)"
trap 'rm -rf "$work"' EXIT
cd "$work"

gh release download "v$VERSION" --repo "$REPO" --pattern "$ZIP"
echo "$SHA256  $ZIP" | shasum -a 256 -c -
gh attestation verify "$ZIP" -R "$REPO" \
	--signer-workflow "$REPO/.github/workflows/release.yml" \
	--source-ref "refs/tags/v$VERSION" --source-digest "$COMMIT"

ditto -x -k "$ZIP" .
cd "Insomnia-$VERSION-macos"
./install.sh --allow-unverified-origin --app ./Insomnia.app
open "$APP"
echo "If macOS blocks the first launch: System Settings > Privacy & Security > Open Anyway."
