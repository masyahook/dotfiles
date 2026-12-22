# dotfiles

My personal shell setup: zsh + [oh-my-zsh](https://ohmyz.sh/) + [starship](https://starship.rs/) prompt + [mcfly](https://github.com/cantino/mcfly) history search + [eza](https://github.com/eza-community/eza) for `ls`, [glow](https://github.com/charmbracelet/glow) for rendering Markdown, [lazygit](https://github.com/jesseduffield/lazygit), [Neovim](https://neovim.io/) with [LazyVim](https://www.lazyvim.org/), [herdr](https://herdr.dev/) for running coding agents side by side, a simplified copy of my [Claude Code](https://claude.com/claude-code) settings (including personal agents/commands/skills/rules shared across projects), and my [iTerm2](https://iterm2.com/) preferences (macOS only).

## New Mac: one command

Open Terminal and paste:

```sh
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/masyahook/dotfiles/main/bootstrap.sh)"
```

`bootstrap.sh` installs Homebrew and `gh`, logs you in to GitHub in the browser, clones this repo to `~/Developer/dotfiles` (or pulls it if it's already there), then runs `new-mac.sh`:
1. Installs every app and CLI tool in `Brewfile`.
2. Installs Claude Code.
3. Runs `install.sh` (shell, nvim, Claude, iTerm config — see below).
4. Runs `macos.sh`: keyboard shortcuts (Option+Space language switch, Raycast on Cmd+Space, OpenSuperWhisper on Option+\`), ABC + Russian keyboards, no autocorrect.

**Re-running is safe.** Paste the same command again any time, e.g. after adding an app to `Brewfile` or a config to this repo: installed apps are skipped, unchanged config files are left alone, and only what's new gets installed. At the end it prints the manual steps left (logins, permissions, secrets). To add an app later, add a line to `Brewfile` (`brew search <name>` finds it) and run `brew bundle --file=Brewfile`.

## Layout

| Path | Installs to |
|---|---|
| `zsh/.zshrc` | `~/.zshrc` |
| `zsh/.zshenv` | `~/.zshenv` (puts `~/.local/bin` on `PATH` before `.zshrc` runs) |
| `nvim/` | `~/.config/nvim/` (LazyVim starter) |
| `bin/herdr-layout` | `~/.local/bin/herdr-layout` |
| `starship/starship.toml` | `~/.config/starship.toml` |
| `git/ignore` | `~/.config/git/ignore` (global gitignore) |
| `ccstatusline/settings.json` | `~/.config/ccstatusline/settings.json` (Claude Code status line) |
| `git/.gitconfig.template` | `~/.gitconfig` (rendered with your name/email) |
| `env/.env.example` | `~/.env` (template — fill in your own keys) |
| `claude/settings.json`, `keybindings.json`, `statusline.sh`, `CLAUDE.md` | every `CLAUDE_CONFIG_DIR` account dir found (`~/.claude`, `~/.claude-*`) |
| `claude/mods/` | `~/.config/claude-mods/` — Claude Code mods (e.g. `subagent-row`, the subagent status rows), loaded via `env.CLAUDE_CODE_PLUGIN_DIRS` in settings.json |
| `claude/agents/`, `commands/`, `output-styles/`, `rules/`, `skills/` | same account dirs — personal-default agents/commands/output-styles/rules/skills available in every project, unless a project defines its own |
| `claude/hooks/` | `~/.config/claude-hooks/` — hook scripts run from settings.json (e.g. `session_title.py`, which keeps session names meaningful) |
| `iterm2/open-file` | `~/.config/iterm2/open-file` — iTerm2 Cmd+click handler (Markdown in a glow pane, code in VS Code) |
| `iterm2/com.googlecode.iterm2.plist` | imported into the `com.googlecode.iterm2` preferences domain (macOS only) |
| `fonts/register-fonts.swift` | run by `install.sh` after brew installs FiraCode Nerd Font, so macOS (and iTerm2) actually list it |
| `iterm2/Oxocarbon.itermcolors` | standalone copy of the iTerm2 color theme (import manually, not touched by `install.sh`) |

`install.sh` **copies** these into place (it does not symlink), backing up any existing file at the destination as `<file>.bak.<timestamp>` first. Re-run it any time after pulling repo changes to re-apply them.

## Install

### macOS

```sh
git clone https://github.com/masyahook/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
exec zsh
```

Requires [Homebrew](https://brew.sh) — the script installs it automatically if missing, then uses it to install `zsh`, `starship`, `eza`, `mcfly`, and `iTerm2` (via `brew install --cask iterm2`, skipped if already installed).

### Linux (Debian/Ubuntu-based)

```sh
git clone https://github.com/masyahook/dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
exec zsh
```

Uses `apt-get` for `zsh`/`git`/`curl`, and upstream install scripts for `starship` and `mcfly` (no Homebrew dependency). For other distros, install `zsh`, `starship`, `eza`, and `mcfly` manually first, then run `./install.sh`.

## What the installer does

1. Installs `zsh`, `git`, `curl` via the system package manager
2. Installs `oh-my-zsh` plus the `zsh-syntax-highlighting` and `zsh-autosuggestions` plugins
3. Installs `starship`, `eza`, `mcfly`, `ripgrep`, `fd`, `jq`, `neovim`, `herdr`, `gh`, `wget`, `uv`, `glow` and `lazygit` if not already present (on Linux, user-level tools go to `~/.local/bin`, so no sudo prompt)
4. Copies `.zshrc`, `.zshenv`, `starship.toml`, the Neovim config and `bin/` scripts into place (backing up existing files), then installs the LazyVim plugins
5. Copies the Claude Code config into every `CLAUDE_CONFIG_DIR` account directory it finds under `$HOME` (`~/.claude`, plus any `~/.claude-<alias>` from a `CLAUDE_CONFIG_DIR=... claude` shell alias) — settings, key bindings, status line script, global `CLAUDE.md`, and the personal agents/commands/output-styles/rules/skills
6. On macOS: installs iTerm2 (if missing) and FiraCode Nerd Font (registered with macOS so iTerm2 sees it), installs `open-file` and links iTerm2's `cc-status` into `~/.config/iterm2/`, and imports `iterm2/com.googlecode.iterm2.plist` into its preferences (restart iTerm2 to pick it up)
7. Prompts for your git name/email and writes `~/.gitconfig` from the template (skipped if `~/.gitconfig` already exists)
8. Installs herdr's Claude integration (session restore) and herdr's skill into `~/.claude`
9. Copies `env/.env.example` to `~/.env` **only if `~/.env` doesn't already exist** — it will not touch or overwrite real secrets

## Secrets

`~/.env` is sourced by `.zshrc` but is **never committed** — `env/.env.example` only ships placeholder values for `GITHUBTOKEN`, `GITHUBEMAIL`, `GITHUBUSERNAME`, `GITHUB_PERSONAL_ACCESS_TOKEN`, and `WANDB_API_KEY`. After install, edit `~/.env` and fill in your real keys.

### Automic Vault (moving secrets out of `.env`)

[Automic Vault](https://gh.hhj520.top/automic-vault/automic-vault) keeps secrets in the macOS Keychain and hands them to one command at a time: `av inject +WANDB_API_KEY -- python train.py`. Secrets with iCloud sync on arrive on a new Mac by themselves; access rules don't sync and can only be set in the app.

- The Brewfile installs the app; `zsh/.zshenv` puts `av` on `PATH`.
- `automic-vault/setup.sh` walks through the app-only steps (my preferred Access Levels are written there). `new-mac.sh` runs it.
- Adding secrets is manual: `av save NAME`, or `automic-vault/import-env.sh FILE [PROJECT_DIR]` to copy a `.env` file into the vault without changing the file. No secret names are kept in this repo.

## Claude Code config

`claude/` holds just the personal-preference pieces of a Claude Code setup — status line scripts, key bindings, top-level `settings.json`, and personal-default agents/commands/output-styles/rules/skills — not the full `~/.claude` directory (which also holds session history, caches, and other machine/account-specific state that isn't portable).

`install.sh` installs the `claude/` content into `~/.claude` (and into any other `~/.claude-*` config dir it finds). A project's own `.claude/` (agents, commands, rules, skills) still takes precedence over these personal defaults when both define something with the same name.

## Insomnia (keep the Mac awake)

`insomnia/install.sh` installs [Insomnia](https://github.com/krishhgg/Insomnia), a menu bar app that keeps the Mac awake with the lid closed. It's not on Homebrew (the `insomnia` cask is an unrelated API client), so the script downloads a pinned GitHub release, checks its checksum and build attestation, then runs the app's own installer, which asks for your password to add a sudoers rule for `pmset`. `new-mac.sh` runs it. To upgrade, bump `VERSION`, `SHA256` and `COMMIT` from the release notes.

## herdr (agents side by side)

[herdr](https://herdr.dev/) is a terminal multiplexer built for coding agents: a background server keeps every pane running after you disconnect, and a sidebar shows each agent's state (`working`, `blocked`, `done`). Run `herdr` to attach, `ctrl+b` then `q` to detach. Start with the mouse; `ctrl+b` then `?` lists keybindings.

`herdr-layout` builds workspaces from `~/.config/herdr/layout.tsv` (not in this repo — it names your projects). One tab-separated line per workspace:

```
my-project	~/Developer/my-project
```

Each workspace gets a `code` tab (Neovim) and an `agents` tab (two Claude panes). An optional third column `KEY=VALUE` sets an environment variable for every pane in that workspace. Re-running skips workspaces that already exist.

## firstmate (a crew of agents, one chat)

`firstmate/install.sh` clones [firstmate](https://github.com/kunchenguid/firstmate) to `~/Developer/firstmate` and installs the tools it needs: `treehouse`, `no-mistakes`, `gh-axi`, `chrome-devtools-axi`, `lavish-axi`, `tasks-axi` and `quota-axi` (herdr, `jq`, `gh` and node come from the Brewfile). It also sets `config/backend` to `herdr`, so crew tabs open in herdr. `new-mac.sh` runs it; re-run it any time to update.

Run `firstmate` (`bin/firstmate`, installed to `~/.local/bin`). It starts the herdr server if needed, opens a `firstmate` workspace running Claude in the clone, and attaches you to herdr. The first mate then opens its crewmates and second mates as tabs in that same session. Inside herdr, it only creates the workspace.

## iTerm2 (macOS only)

`iterm2/com.googlecode.iterm2.plist` is a `defaults export com.googlecode.iterm2` snapshot of my iTerm2 preferences (profiles, colors, key mappings). `install.sh` installs iTerm2 via Homebrew if it's missing and imports this file with `defaults import`; restart iTerm2 afterwards to pick it up. Skipped entirely on Linux — no terminal emulator to install there (e.g. on a headless cluster box).

The theme is [Oxocarbon](https://github.com/nyoom-engineering/oxocarbon) with separate light/dark variants (P3 color space). It's already baked into the plist's Default profile; `iterm2/Oxocarbon.itermcolors` is the same palette as a standalone file for anyone who only wants the colors (iTerm2 → Settings → Profiles → Colors → Color Presets… → Import).
