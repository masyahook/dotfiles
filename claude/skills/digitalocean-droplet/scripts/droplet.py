"""Create, list, or delete a DigitalOcean droplet, or park it as a snapshot and bring it back.

Usage:
    set -a; source ~/.env; set +a
    uv run --with pydo python droplet.py create [name] [--size s-1vcpu-2gb] [--region fra1]
    uv run --with pydo python droplet.py list
    uv run --with pydo python droplet.py delete <droplet_id>
    uv run --with pydo python droplet.py down [name]   # shut down, snapshot, delete droplet
    uv run --with pydo python droplet.py up [name] [--size s-1vcpu-2gb]   # from latest snapshot
"""

from __future__ import annotations

import argparse
import os
import subprocess
import time
from datetime import datetime

from pydo import Client


def _client() -> Client:
    """Build a DigitalOcean client from the DIGITALOCEAN_TOKEN env var."""
    return Client(token=os.environ["DIGITALOCEAN_TOKEN"])


def _ssh_key_id(client: Client) -> int:
    """Return the id of the account's only SSH key."""
    keys = client.ssh_keys.list()["ssh_keys"]
    if len(keys) != 1:
        raise SystemExit(f"expected exactly 1 SSH key on the account, found {len(keys)}")
    return keys[0]["id"]


def create(name: str, size: str, region: str) -> None:
    """Create an Ubuntu 24.04 droplet with the account's SSH key and print its IP.

    Args:
        name: Droplet name.
        size: DigitalOcean size slug, e.g. "s-1vcpu-2gb".
        region: Region slug, e.g. "fra1".

    Example:
        >>> create("scratch", "s-1vcpu-2gb", "fra1")  # doctest: +SKIP
        created droplet 603446159
        ssh root@203.0.113.10
    """
    client = _client()
    droplet_id = client.droplets.create(
        body={
            "name": name,
            "region": region,
            "size": size,
            "image": "ubuntu-24-04-x64",
            "ssh_keys": [_ssh_key_id(client)],
            "monitoring": True,
        }
    )["droplet"]["id"]
    print(f"created droplet {droplet_id}")

    ip = _wait_for_ip(client, droplet_id)
    _wait_for_ssh(ip)
    print(f"ssh root@{ip}")


def _wait_for_ip(client: Client, droplet_id: int) -> str:
    """Poll until the droplet is active and return its public IPv4."""
    for _ in range(60):
        droplet = client.droplets.get(droplet_id=droplet_id)["droplet"]
        if droplet["status"] == "active":
            return next(n["ip_address"] for n in droplet["networks"]["v4"] if n["type"] == "public")
        time.sleep(5)
    raise SystemExit(f"droplet {droplet_id} not active after 5 minutes")


def _wait_for_ssh(ip: str) -> None:
    """Poll until root SSH login works (sshd starts about a minute after boot)."""
    # DigitalOcean reuses IPs, so drop any stale host key for this one
    subprocess.run(["ssh-keygen", "-R", ip], capture_output=True)
    for _ in range(30):
        result = subprocess.run(
            ["ssh", "-o", "StrictHostKeyChecking=accept-new", "-o", "ConnectTimeout=10",
             "-o", "BatchMode=yes", f"root@{ip}", "true"],
            capture_output=True,
        )
        if result.returncode == 0:
            return
        time.sleep(10)
    raise SystemExit(f"SSH to {ip} not working after 5 minutes (is your key in ssh-agent?)")


def _wait_for_action(client: Client, action_id: int, what: str, minutes: int) -> None:
    """Poll a droplet action until it completes; raise if it errors or times out."""
    for _ in range(minutes * 6):
        status = client.actions.get(action_id=action_id)["action"]["status"]
        if status == "completed":
            return
        if status == "errored":
            raise SystemExit(f"{what} failed (action {action_id})")
        time.sleep(10)
    raise SystemExit(f"{what} not done after {minutes} minutes (action {action_id})")


def _droplet_by_name(client: Client, name: str) -> dict | None:
    """Return the droplet with this name, None if there is none, or raise if several."""
    droplets = client.droplets.list(name=name)["droplets"]
    if len(droplets) > 1:
        raise SystemExit(f"{len(droplets)} droplets named {name}; delete the extras first")
    return droplets[0] if droplets else None


def _snapshots(client: Client, name: str) -> list[dict]:
    """Return this box's snapshots (named "<name>-<timestamp>"), oldest first."""
    snaps = client.snapshots.list(resource_type="droplet", per_page=200)["snapshots"]
    return sorted((s for s in snaps if s["name"].startswith(f"{name}-")), key=lambda s: s["created_at"])


def down(name: str) -> None:
    """Shut the droplet down, snapshot its disk, delete it, then delete older snapshots.

    The droplet is only deleted after DigitalOcean reports the snapshot as completed.

    Args:
        name: Droplet name; the snapshot is named "<name>-<YYYYmmdd-HHMM>".

    Example:
        >>> down("claude-box")  # doctest: +SKIP
        shutting down droplet 603901528
        snapshotting as claude-box-20260930-1900 (takes a few minutes)
        snapshot claude-box-20260930-1900 saved (6.2 GB)
        deleted droplet 603901528
        deleted old snapshot claude-box-20260927-1830
    """
    client = _client()
    droplet = _droplet_by_name(client, name)
    if droplet is None:
        raise SystemExit(f"no droplet named {name}")
    droplet_id = droplet["id"]

    if droplet["status"] != "off":
        print(f"shutting down droplet {droplet_id}")
        action = client.droplet_actions.post(droplet_id=droplet_id, body={"type": "shutdown"})
        _wait_for_action(client, action["action"]["id"], "shutdown", minutes=5)

    snap_name = f"{name}-{datetime.now():%Y%m%d-%H%M}"
    print(f"snapshotting as {snap_name} (takes a few minutes)")
    action = client.droplet_actions.post(
        droplet_id=droplet_id, body={"type": "snapshot", "name": snap_name}
    )
    _wait_for_action(client, action["action"]["id"], "snapshot", minutes=60)

    saved = [s for s in _snapshots(client, name) if s["name"] == snap_name]
    if len(saved) != 1:
        raise SystemExit(f"snapshot {snap_name} not found after completing; droplet NOT deleted")
    print(f"snapshot {snap_name} saved ({saved[0]['size_gigabytes']} GB)")

    client.droplets.destroy(droplet_id=droplet_id)
    print(f"deleted droplet {droplet_id}")
    for old in _snapshots(client, name):
        if old["id"] != saved[0]["id"]:
            client.snapshots.delete(snapshot_id=old["id"])
            print(f"deleted old snapshot {old['name']}")


def up(name: str, size: str) -> None:
    """Create the droplet from its latest snapshot and print its IP.

    Args:
        name: Droplet name; its snapshots are named "<name>-<timestamp>".
        size: DigitalOcean size slug; its disk must be at least the snapshot's min disk size.

    Example:
        >>> up("claude-box", "s-1vcpu-2gb")  # doctest: +SKIP
        creating claude-box from snapshot claude-box-20260930-1900 in fra1
        created droplet 604112233
        IP=203.0.113.11
    """
    client = _client()
    if _droplet_by_name(client, name) is not None:
        raise SystemExit(f"a droplet named {name} already exists; run `list`")
    snaps = _snapshots(client, name)
    if not snaps:
        raise SystemExit(f"no snapshot named {name}-*; build a box with setup-box.sh instead")
    snap = snaps[-1]
    region = snap["regions"][0]

    print(f"creating {name} from snapshot {snap['name']} in {region}")
    droplet_id = client.droplets.create(
        body={
            "name": name,
            "region": region,
            "size": size,
            "image": int(snap["id"]),
            "ssh_keys": [_ssh_key_id(client)],
            "monitoring": True,
        }
    )["droplet"]["id"]
    print(f"created droplet {droplet_id}")

    ip = _wait_for_ip(client, droplet_id)
    _wait_for_ssh(ip)
    print(f"IP={ip}")


def list_droplets() -> None:
    """Print every droplet and every droplet snapshot."""
    client = _client()
    for d in client.droplets.list()["droplets"]:
        ip = next((n["ip_address"] for n in d["networks"]["v4"] if n["type"] == "public"), "-")
        print(d["id"], d["name"], d["status"], ip, d["size_slug"])
    for s in client.snapshots.list(resource_type="droplet", per_page=200)["snapshots"]:
        print("snapshot", s["id"], s["name"], f"{s['size_gigabytes']}GB", s["created_at"])


def delete(droplet_id: int) -> None:
    """Destroy a droplet (stops billing)."""
    _client().droplets.destroy(droplet_id=droplet_id)
    print(f"deleted droplet {droplet_id}")


def main() -> None:
    """Parse the command line and run the chosen action."""
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="cmd", required=True)
    create_p = sub.add_parser("create")
    create_p.add_argument("name", nargs="?", default="scratch")
    create_p.add_argument("--size", default="s-1vcpu-2gb")
    create_p.add_argument("--region", default="fra1")
    sub.add_parser("list")
    delete_p = sub.add_parser("delete")
    delete_p.add_argument("droplet_id", type=int)
    down_p = sub.add_parser("down")
    down_p.add_argument("name", nargs="?", default="claude-box")
    up_p = sub.add_parser("up")
    up_p.add_argument("name", nargs="?", default="claude-box")
    up_p.add_argument("--size", default="s-1vcpu-2gb")
    args = parser.parse_args()

    if args.cmd == "create":
        create(args.name, args.size, args.region)
    elif args.cmd == "list":
        list_droplets()
    elif args.cmd == "delete":
        delete(args.droplet_id)
    elif args.cmd == "down":
        down(args.name)
    else:
        up(args.name, args.size)


if __name__ == "__main__":
    main()
