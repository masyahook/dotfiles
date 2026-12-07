# Loaded before .zshrc, so tools in ~/.local/bin (starship, mcfly, herdr, nvim) are found
# when .zshrc initialises them.
export PATH="$HOME/.local/bin:$PATH"

# Automic Vault CLI (`av`); the cask doesn't link it into PATH.
[ -d "/Applications/Automic Vault.app/Contents/MacOS" ] && export PATH="$PATH:/Applications/Automic Vault.app/Contents/MacOS"
