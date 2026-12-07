#!/usr/bin/env bash
# macOS keyboard settings: shortcuts, input languages, typing behaviour. Safe to re-run.
# Some changes only apply after logging out and back in.
set -euo pipefail

log() { printf '\033[1;34m==>\033[0m %s\n' "$1"; }

# A system shortcut is (enabled, ASCII char, key code, modifier mask). Space = char 32, key 49.
# Modifier masks: Option = 524288, Cmd = 1048576.
hotkey() {
	local id="$1" enabled="$2" char="$3" key="$4" mods="$5"
	defaults write com.apple.symbolichotkeys AppleSymbolicHotKeys -dict-add "$id" \
		"<dict><key>enabled</key><$enabled/><key>value</key><dict><key>parameters</key><array><integer>$char</integer><integer>$key</integer><integer>$mods</integer></array><key>type</key><string>standard</string></dict></dict>"
}

log "Keyboard shortcuts"
hotkey 60 true 32 49 524288   # Option+Space: switch to previous input language
hotkey 64 false 32 49 1048576 # Turn off Spotlight's Cmd+Space (Raycast uses it)

log "Input languages: ABC + Russian"
defaults write com.apple.HIToolbox AppleEnabledInputSources -array \
	'<dict><key>InputSourceKind</key><string>Keyboard Layout</string><key>KeyboardLayout ID</key><integer>252</integer><key>KeyboardLayout Name</key><string>ABC</string></dict>' \
	'<dict><key>InputSourceKind</key><string>Keyboard Layout</string><key>KeyboardLayout ID</key><integer>19456</integer><key>KeyboardLayout Name</key><string>Russian</string></dict>' \
	'<dict><key>Bundle ID</key><string>com.apple.CharacterPaletteIM</string><key>InputSourceKind</key><string>Non Keyboard Input Method</string></dict>' \
	'<dict><key>Bundle ID</key><string>com.apple.PressAndHold</string><key>InputSourceKind</key><string>Non Keyboard Input Method</string></dict>'

log "Typing: no autocorrect, smart quotes/dashes or double-space period"
defaults write -g NSAutomaticSpellingCorrectionEnabled -bool false
defaults write -g NSAutomaticQuoteSubstitutionEnabled -bool false
defaults write -g NSAutomaticDashSubstitutionEnabled -bool false
defaults write -g NSAutomaticPeriodSubstitutionEnabled -bool false

log "App hotkeys: Raycast Cmd+Space, OpenSuperWhisper Option+\`"
defaults write com.raycast.macos raycastGlobalHotkey "Command-49"
OSW_KEY='{"carbonModifiers":2048,"carbonKeyCode":50}'
defaults write fr.my-monkey.opensuperwhisper KeyboardShortcuts_toggleRecord -string "$OSW_KEY"
defaults write fr.my-monkey.opensuperwhisper KeyboardShortcuts_recordTriggerSlot0 -string "$OSW_KEY"
defaults write fr.my-monkey.opensuperwhisper recordingTriggers -string "{\"triggers\":[{\"keyCombo\":{\"_0\":$OSW_KEY}}]}"

log "OpenSuperWhisper dictionary (spoken -> written)"
# Stored as JSON bytes. Add entries here: {"original": heard, "replacement": written, ...}.
OSW_DICT='[{"original":"wasti","replacement":"VastAI","spacing":"standalone","isRegex":false,"alternates":[],"id":"DC7E62D5-C76C-485E-BFB5-E9E98FB3674A"}]'
defaults write fr.my-monkey.opensuperwhisper customDictionaryData -data "$(printf '%s' "$OSW_DICT" | xxd -p | tr -d '\n')"
defaults write fr.my-monkey.opensuperwhisper customDictionaryEnabled -bool true

# Make the system shortcuts take effect without a logout.
/System/Library/PrivateFrameworks/SystemAdministration.framework/Resources/activateSettings -u
