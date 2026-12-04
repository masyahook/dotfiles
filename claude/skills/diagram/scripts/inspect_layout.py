#!/usr/bin/env python3
"""Measure a rendered diagram so spacing judgements are numbers, not squinting.

Two modes:

  --gutters   Report the ink bounding box and every empty band wider than a few
              points, in canvas coordinates. This is how you verify the outer
              margins match each other and that the gaps between panels are
              even. Eyeballing a 1672pt-wide PNG scaled into a chat window
              cannot tell 19pt from 30pt; this can.

  --crop      Write a tight crop at full 2x resolution so you can actually see
              whether a label is touching a border or a corner radius is wrong.
              Pass canvas coordinates with y measured DOWN from the top, which
              is what you read off the rendered image.

Examples:
  python inspect_layout.py my_diagram_2x.png --gutters
  python inspect_layout.py my_diagram_2x.png --gutters --skip-rows 395,425
  python inspect_layout.py my_diagram_2x.png --crop 1060,265,1240,445 --out card.png
"""
from __future__ import annotations

import argparse
from pathlib import Path

from PIL import Image


def _scale(im: Image.Image, canvas_width: float) -> float:
    return im.size[0] / canvas_width


def gutters(path: Path, canvas_width: float, skip_rows: tuple[float, float] | None,
            min_width: float, threshold: int) -> None:
    im = Image.open(path).convert("L")
    w, h = im.size
    scale = _scale(im, canvas_width)
    px = im.load()

    skip = None
    if skip_rows:
        skip = (skip_rows[0] * scale, skip_rows[1] * scale)

    has_ink = [False] * w
    for x in range(w):
        for y in range(0, h, 2):
            if skip and skip[0] <= y <= skip[1]:
                continue
            if px[x, y] < threshold:
                has_ink[x] = True
                break

    inked = [x for x in range(w) if has_ink[x]]
    if not inked:
        print("No ink found; is the threshold too low?")
        return
    print(f"canvas width {canvas_width:.0f}pt, image {w}x{h} (scale {scale:g}x)")
    print(f"ink spans x {inked[0] / scale:.1f} .. {inked[-1] / scale:.1f}pt")
    print(f"left margin {inked[0] / scale:.1f}pt, right margin {(w - 1 - inked[-1]) / scale:.1f}pt")
    if skip_rows:
        print(f"(ignoring rows y {skip_rows[0]:.0f}..{skip_rows[1]:.0f}, "
              "so a horizontal connector does not hide a gutter)")

    print(f"empty vertical bands wider than {min_width:.0f}pt:")
    start = None
    for x in range(w + 1):
        empty = x < w and not has_ink[x]
        if empty and start is None:
            start = x
        elif not empty and start is not None:
            lo, hi = start / scale, (x - 1) / scale
            if hi - lo >= min_width:
                print(f"  {lo:8.1f} .. {hi:8.1f}   width {hi - lo:6.1f}pt")
            start = None


def crop(path: Path, canvas_width: float, box: tuple[float, float, float, float],
         out: Path) -> None:
    im = Image.open(path)
    scale = _scale(im, canvas_width)
    x1, y1, x2, y2 = (round(v * scale) for v in box)
    im.crop((x1, y1, x2, y2)).save(out)
    print(f"Wrote {out} ({x2 - x1}x{y2 - y1}px) "
          f"for canvas box x {box[0]:.0f}..{box[2]:.0f}, y-from-top {box[1]:.0f}..{box[3]:.0f}")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__,
                                     formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("image", type=Path, help="Rendered PNG, ideally the _2x one")
    parser.add_argument("--canvas-width", type=float, default=1672,
                        help="Canvas width in points (default 1672)")
    parser.add_argument("--gutters", action="store_true", help="Report margins and empty bands")
    parser.add_argument("--skip-rows", help="y1,y2 rows to ignore, e.g. a connector's row band")
    parser.add_argument("--min-width", type=float, default=5, help="Smallest band to report")
    parser.add_argument("--threshold", type=int, default=245,
                        help="Grey level below which a pixel counts as ink")
    parser.add_argument("--crop", help="x1,y1,x2,y2 in canvas points, y measured from the top")
    parser.add_argument("--out", type=Path, default=Path("crop.png"), help="Crop output path")
    args = parser.parse_args()

    if not args.gutters and not args.crop:
        parser.error("choose --gutters or --crop")
    skip = tuple(float(v) for v in args.skip_rows.split(",")) if args.skip_rows else None
    if args.gutters:
        gutters(args.image, args.canvas_width, skip, args.min_width, args.threshold)
    if args.crop:
        box = tuple(float(v) for v in args.crop.split(","))
        crop(args.image, args.canvas_width, box, args.out)


if __name__ == "__main__":
    main()
