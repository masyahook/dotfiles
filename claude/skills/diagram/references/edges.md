# Connectors

Under `neato -n2` Graphviz does not route edges for you. Every connector is a
B-spline whose control points you write out, which is what makes the arrows in
these diagrams sit exactly where you want instead of cutting across cards.

## The pos format

```
pos="e,HX,HY  P0  P1 P2 P3  P4 P5 P6  ..."
```

- `e,HX,HY` is where the arrowhead tip lands. Omit it and pass
  `arrowhead="none"` for a plain line.
- The remaining points are a cubic B-spline: `P0` is the start, then every
  group of three adds a segment. **The point count must be `1 + 3k`** - 4, 7,
  10, 13, 16, 19 and so on. Get this wrong and Graphviz silently draws
  something odd, which is a slow bug to find, so count before you render.
- Coordinates are canvas points in the same y-up frame as `pos` on nodes.

Always set `headclip="false" tailclip="false"`. Otherwise Graphviz trims the
spline to each node's bounding box and your carefully chosen endpoints move.

## A straight arrow

Four points, evenly spread, with the head a few points short of the target so
the arrowhead has somewhere to sit:

```
  a -> b [pos="e,826,370 793,370 802,370 811,370 818,370",
          color="#1B2B4B", penwidth="2.15", arrowsize="1.05",
          arrowhead="normal", headclip="false", tailclip="false"];
```

## Rounded corners

A corner is one short segment whose two control points sit just inside the
turn. To go right along y=474, then turn up at x=770:

```
761,474  767,474 770,475 770,481   770,498 770,515 770,532
```

Read that as: arrive at `761,474`; the corner segment ends at `770,481`, pulled
round by controls at `767,474` and `770,475`; then straight up. Six to nine
points of radius reads as a deliberate rounded corner. Reuse these offsets
across a diagram so all the corners match.

## Weights

| Connector | penwidth |
| --- | --- |
| Main flow between panels | 2.15 - 2.3 |
| Merged trunk carrying several inputs | 2.6 |
| Inside a panel | 1.8 - 2.0 |

Arrowheads are `arrowsize="1.05"` on main flows, `0.85` inside a panel.
Connectors are normally the primary navy; use the accent blue only when the arrow
itself is the thing you want noticed, such as a loop-back.

## Joining several flows into one

Two inputs meeting a single destination look best as a trunk rather than two
separate arrowheads. Use an invisible zero-size point node as the junction,
run each input into it with `arrowhead="none"`, then one arrow onward:

```
  join [shape="point", style="invis", label="", width="0", height="0", pos="1020,270!"];
  returned_card -> join [pos="973,370 ... 1021,270 1029,270", arrowhead="none", ...];
  expected_card -> join [pos="573,166 ... 1021,270 1029,270", arrowhead="none", ...];
  join -> target  [pos="e,1055,270 1029,270 1036,270 1043,270 1049,270", ...];
```

Both input splines must end at the same coordinates so the trunk looks like one
line. Note the point node still needs `width="0" height="0"` alongside
`style="invis"`, or it reserves space.

## Forking one source into two

The mirror image, and the cleanest way to show "this thing feeds two places".
Leave the source's edge at two different heights on the same border so the two
arrows never overlap, run both to a shared turn column, then diverge:

```
  src -> up   [pos="e,425,370 277,310 ... 340,313 340,319 ... 343,370 349,370 ... 416,370", ...];
  src -> down [pos="e,425,166 277,226 ... 340,223 340,217 ... 343,166 349,166 ... 416,166", ...];
```

Put the source's centre at the mean of the two targets' centres and the fork
comes out symmetric with no further fiddling.

## Labelling a connector

Graphviz edge labels are not reliably placed under `-n2`, so use a separate
`shape="plain"` node positioned against the spline by hand. Sit it about 20pt
off the segment it describes, measure its width, and check the far end clears
the node it points at by 12pt or more - a label touching a card border is the
usual outcome of guessing.

## Routing rules of thumb

- Keep every main flow arrow at the same y across the whole diagram. A single
  consistent flow line does more for legibility than any other choice here.
- Run vertical risers through the gaps between panels, not across them. Centre
  the riser in its gap; a riser 6pt from one border and 13pt from the other
  looks like a mistake.
- Before committing a route, list what occupies the band it crosses. A
  horizontal run at a given y passes under or over every card in that row, and
  the collision is obvious in the render but invisible in the source.
- When an arrow must point at an icon rather than a box, aim a little short of
  the icon's bounding box - PNG icons have transparent padding, so a tip
  exactly on the bbox edge looks detached.
