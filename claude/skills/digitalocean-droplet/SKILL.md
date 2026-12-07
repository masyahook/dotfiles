---
name: digitalocean-droplet
description: Use when the user wants to spin up, list, SSH into, or delete a personal DigitalOcean droplet (a cheap VPS "pod") from their laptop — not tied to any project. Creates an Ubuntu 24.04 droplet via the DigitalOcean Python SDK and prints the SSH command.
---

# DigitalOcean droplet (laptop-level, not project-specific)

Creates a basic VPS you can SSH into. It only sets up the machine — no Docker, firewall, or app.

## Setup already done on this laptop

- API token: `DIGITALOCEAN_TOKEN` in `~/.env` (exported there).
- One SSH key (`masya-macbook`, your `~/.ssh/id_rsa`) is uploaded to the account. The script
  attaches it to every droplet and refuses to run if the account has more or fewer than one key.
- `id_rsa` has a passphrase, so it must be in ssh-agent first. If `ssh-add -l` says "no
  identities", ask the user to run `ssh-add --apple-use-keychain ~/.ssh/id_rsa` in a normal
  terminal (it cannot prompt inside Claude Code's `!` prefix).

## Defaults

Ubuntu 24.04, size `s-1vcpu-2gb` (1 vCPU / 2GB / 50GB, $12/mo), region `fra1` (Frankfurt).
Prices change — check with the API before quoting one.

## Commands

Run from `~/.claude-personal/skills/digitalocean-droplet/scripts/`:

    set -a; source ~/.env; set +a
    uv run --with pydo python droplet.py create [name] [--size SLUG] [--region SLUG]
    uv run --with pydo python droplet.py list
    uv run --with pydo python droplet.py delete <droplet_id>
    uv run --with pydo python droplet.py down [name]   # shutdown -> snapshot -> delete
    uv run --with pydo python droplet.py up [name]     # create from latest snapshot

`create` waits until the droplet is active and SSH works (about 1-2 minutes), then prints
`ssh root@<ip>`. Give the user that command.

## Claude dev box: park and resume (normal weekly use)

To save money the box only exists while the user works. Between uses it is kept as a
snapshot named `claude-box-<YYYYmmdd-HHMM>` (only the newest is kept).

    scripts/claude-box/box-down.sh          # backup-box.sh, then shutdown, snapshot, delete
    scripts/claude-box/box-up.sh [size]     # create from newest snapshot, repoint `ssh box`

- `down` deletes the droplet only after the snapshot is reported completed, then deletes
  older snapshots. The snapshot has everything on disk (logins, repos, venvs); running
  processes are lost, so after `up` run `herdr-layout` on the box.
- New IP every time; `box-up.sh` repoints `ssh box` via `point-box.sh`.
- Only run `box-down.sh` when the user asks — it deletes the droplet.


## Rules

- A droplet bills (about $0.018/hour for the default size) until deleted. After creating one,
  tell the user its id, price, and that `delete` stops billing.
- Only create or delete when the user asks. Confirm the id before deleting.
- Never print the token.
