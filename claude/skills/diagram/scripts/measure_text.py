#!/usr/bin/env python3
"""Measure rendered label sizes in points, using the diagram's font.

Run this BEFORE choosing card widths and font sizes. Graphviz places
hand-positioned text without any overflow feedback, so a label 3pt too wide for
its card silently spills over the border and you only notice it in the render.
Measuring first turns a render-and-squint loop into arithmetic.

Examples:
  python measure_text.py --size 24.5 --bold "Selected Value Sets"
  python measure_text.py --size 15.5 "Kept value sets from three code systems"
  python measure_text.py --batch labels.tsv     # lines of: size<TAB>bold|regular<TAB>text
  echo "17\tbold\tSNOMEDCT" | python measure_text.py --batch -
"""
from __future__ import annotations

import argparse
from pathlib import Path
import subprocess
import sys
import tempfile

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graphviz_env import graphviz_session  # noqa: E402

DEFAULT_FONT = "Helvetica Neue"


def measure(neato: str, env: dict, items: list[tuple[float, str, str]],
            font: str = DEFAULT_FONT) -> list[tuple[float, float]]:
    """Lay out each label as a lone plain node and read back its computed size."""
    lines = ['digraph m { graph [layout="neato", dpi=72];',
             '  node [shape="plain", margin="0"];']
    for i, (size, weight, text) in enumerate(items):
        safe = text.replace("\\", "\\\\").replace('"', '\\"')
        face = f"{font} Bold" if weight == "bold" else font
        lines.append(f'  n{i} [label="{safe}", fontname="{face}", fontsize="{size}"];')
    lines.append("}")
    with tempfile.TemporaryDirectory() as temp:
        probe = Path(temp) / "probe.dot"
        probe.write_text("\n".join(lines), encoding="utf-8")
        out = subprocess.run([neato, "-Tplain", str(probe)], env=env,
                             capture_output=True, text=True, check=True).stdout
    sizes: dict[int, tuple[float, float]] = {}
    for line in out.splitlines():
        if line.startswith("node"):
            parts = line.split()
            sizes[int(parts[1][1:])] = (float(parts[4]) * 72, float(parts[5]) * 72)
    return [sizes[i] for i in range(len(items))]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("text", nargs="*", help="Labels to measure")
    parser.add_argument("--size", type=float, default=14, help="Font size in points")
    parser.add_argument("--bold", action="store_true", help="Use the bold face")
    parser.add_argument("--batch", help="TSV of size<TAB>bold|regular<TAB>text, or - for stdin")
    parser.add_argument("--fits", type=float,
                        help="Box width in points; also report the padding on each side")
    parser.add_argument("--font", default=DEFAULT_FONT,
                        help="Font family; must match the diagram's fontname")
    parser.add_argument("--neato", help="Full path to neato")
    args = parser.parse_args()

    items: list[tuple[float, str, str]] = []
    if args.batch:
        stream = sys.stdin if args.batch == "-" else open(args.batch, encoding="utf-8")
        for raw in stream:
            if not raw.strip():
                continue
            size, weight, text = raw.rstrip("\n").split("\t", 2)
            items.append((float(size), weight.strip(), text))
    for text in args.text:
        items.append((args.size, "bold" if args.bold else "regular", text))
    if not items:
        parser.error("give at least one label, or --batch")

    with graphviz_session(args.neato) as (neato, env):
        results = measure(neato, env, items, args.font)

    for (size, weight, text), (width, height) in zip(items, results):
        line = f"{width:8.1f} x {height:5.1f} pt   {size:>5}/{weight:<7} {text!r}"
        if args.fits:
            pad = (args.fits - width) / 2
            verdict = "OVERFLOWS" if pad < 0 else ("tight" if pad < 8 else "ok")
            line += f"   in {args.fits:.0f}pt box: {pad:+.1f}pt each side [{verdict}]"
        print(line)


if __name__ == "__main__":
    main()
