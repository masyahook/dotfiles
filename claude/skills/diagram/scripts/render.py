#!/usr/bin/env python3
"""Render a hand-positioned Graphviz diagram to PNG (1x and 2x) and SVG.

Always renders with `neato -n2`, which tells Graphviz to use the pos= values
verbatim instead of running a layout pass. Without -n2 the whole drawing
rearranges itself and the composition is lost.

Examples:
  python render.py my_diagram.dot
  python render.py my_diagram.dot --viewport 786,308,1,825,274 --out detail.png
  python render.py *.dot
"""
from __future__ import annotations

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from graphviz_env import graphviz_session, run_neato  # noqa: E402


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("sources", nargs="+", help="One or more .dot files")
    parser.add_argument("--viewport", help="Crop a detail view: w,h,zoom,cx,cy")
    parser.add_argument("--out", help="Output name for a --viewport crop")
    parser.add_argument("--neato", help="Full path to neato")
    args = parser.parse_args()

    with graphviz_session(args.neato) as (neato, env):
        for raw in args.sources:
            source = Path(raw).resolve()
            if not source.is_file():
                raise SystemExit(f"No such diagram source: {source}")
            stem, folder = source.stem, source.parent

            if args.viewport:
                name = args.out or f"{stem}_detail.png"
                warning = run_neato(neato, env, [
                    "-n2", "-Tpng:cairo", "-Gdpi=144", f"-Gviewport={args.viewport}",
                    source.name, "-o", name], cwd=folder)
                print(f"Created {folder / name}{chr(10) + warning if warning else ''}")
                continue

            for fmt, dpi, name in (("png:cairo", 72, f"{stem}.png"),
                                   ("png:cairo", 144, f"{stem}_2x.png"),
                                   ("svg:cairo", 72, f"{stem}.svg")):
                warning = run_neato(neato, env, [
                    "-n2", f"-T{fmt}", f"-Gdpi={dpi}", source.name, "-o", name], cwd=folder)
                print(f"Created {folder / name}")
                # Warnings here are nearly always a missing image= path.
                if warning:
                    print(f"  graphviz said: {warning}")


if __name__ == "__main__":
    main()
