#!/usr/bin/env python3
"""Move a group of nodes by a fixed offset, rewriting every pos= in place.

Requests like "space the panels out a bit" or "shift that column left" mean
moving a dozen coordinated nodes plus the edges between them. Doing that by
hand invites arithmetic slips that are hard to spot in a render. This shifts
whole groups atomically and tells you which edges cross a group boundary so you
know exactly which splines still need rerouting by hand.

Examples:
  # Preview which elements would move
  python shift_nodes.py diagram.dot --prefix sql_ --dx 20 --dry-run

  # Apply several group shifts at once (edges inside a group move with it)
  python shift_nodes.py diagram.dot --prefix extraction_:-1 --prefix search_:10
  python shift_nodes.py diagram.dot --nodes trial_heading_1,trial_heading_2 --dx -10
"""
from __future__ import annotations

import argparse
from pathlib import Path
import re

POINT = re.compile(r"(-?\d+(?:\.\d+)?),(-?\d+(?:\.\d+)?)")
NODE = re.compile(r'^(\s*)([A-Za-z_]\w*)( \[.*?pos=")([^"]*)(".*)$')
EDGE = re.compile(r'^(\s*)([A-Za-z_]\w*) -> ([A-Za-z_]\w*)( \[.*?pos=")([^"]*)(".*)$')


def fmt(value: float) -> str:
    return f"{value:.4f}".rstrip("0").rstrip(".")


def shift(pos: str, dx: float, dy: float) -> str:
    return POINT.sub(
        lambda m: f"{fmt(float(m.group(1)) + dx)},{fmt(float(m.group(2)) + dy)}", pos)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("source", type=Path)
    parser.add_argument("--prefix", action="append", default=[],
                        help="Node-name prefix, optionally PREFIX:DX or PREFIX:DX:DY")
    parser.add_argument("--nodes", help="Comma-separated exact node names")
    parser.add_argument("--dx", type=float, default=0, help="Default x offset in points")
    parser.add_argument("--dy", type=float, default=0, help="Default y offset (positive is up)")
    parser.add_argument("--dry-run", action="store_true", help="Report without writing")
    args = parser.parse_args()

    groups: list[tuple[str, float, float]] = []
    for spec in args.prefix:
        parts = spec.split(":")
        dx = float(parts[1]) if len(parts) > 1 and parts[1] else args.dx
        dy = float(parts[2]) if len(parts) > 2 and parts[2] else args.dy
        groups.append((parts[0], dx, dy))
    exact = {n.strip() for n in args.nodes.split(",")} if args.nodes else set()
    if not groups and not exact:
        parser.error("give --prefix or --nodes")

    def offset(name: str) -> tuple[float, float] | None:
        if name in exact:
            return args.dx, args.dy
        # Longest prefix wins, so search_panel_inner beats search_.
        best = max((g for g in groups if name.startswith(g[0])),
                   key=lambda g: len(g[0]), default=None)
        return (best[1], best[2]) if best else None

    moved, spanning, out = [], [], []
    for line in args.source.read_text(encoding="utf-8").splitlines():
        edge = EDGE.match(line)
        if edge:
            indent, tail, head, pre, pos, post = edge.groups()
            a, b = offset(tail), offset(head)
            if a is not None and a == b:
                out.append(f"{indent}{tail} -> {head}{pre}{shift(pos, *a)}{post}")
                moved.append(f"edge {tail} -> {head}  ({a[0]:+g}, {a[1]:+g})")
            else:
                out.append(line)
                if a is not None or b is not None:
                    spanning.append(f"{tail} -> {head}")
            continue
        node = NODE.match(line)
        if node:
            indent, name, pre, pos, post = node.groups()
            delta = offset(name)
            if delta:
                out.append(f"{indent}{name}{pre}{shift(pos, *delta)}{post}")
                moved.append(f"node {name}  ({delta[0]:+g}, {delta[1]:+g})")
                continue
        out.append(line)

    for entry in moved:
        print(entry)
    print(f"\n{len(moved)} elements shifted"
          + (" (dry run, nothing written)" if args.dry_run else ""))
    if spanning:
        print("\nEdges crossing a group boundary - reroute these splines by hand,\n"
              "since their two endpoints moved by different amounts:")
        for entry in spanning:
            print(f"  {entry}")
    if not args.dry_run:
        args.source.write_text("\n".join(out) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
