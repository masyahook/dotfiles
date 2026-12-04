---
name: diagram
description: Create presentation-grade diagrams - workflow, pipeline, architecture, data-model, or evaluation diagrams - as hand-positioned Graphviz sources rendered to PNG and SVG at slide resolution. Use this whenever someone asks for a diagram, flow chart, schematic, or "a visual of how X works" that will go in a deck, a readme, or a design review, and also when they ask to edit, restyle, relabel, or re-space a diagram already built this way. Bundles a neutral palette, a type scale and stock icons. Do NOT use for whole slide decks or for quick throwaway charts of numeric data.
---

# Diagrams

Build the diagram as a Graphviz source file where **you** choose every
coordinate, then render it with `neato -n2` so Graphviz draws exactly what you
positioned instead of running a layout algorithm. Auto-layout cannot produce
this look: the value is in deliberate alignment, even padding and a consistent
flow line, and none of that survives a solver. In exchange you own the
arithmetic.

That trade is the whole skill. Everything below exists to make the arithmetic
cheap and to catch the two failure modes it invites: text that overflows the
box you drew for it, and spacing that is subtly uneven.

## Font and palette

Default font is Helvetica Neue (macOS). On other systems pick an installed
family (Arial, DejaVu Sans, Inter) and replace it everywhere, including in
`scripts/measure_text.py --font`: measure with the same family you render with,
or every width calculation is off. Extra font files can go in `assets/fonts/`
and are registered automatically. Bold is `fontname="<Family> Bold"`.

The palette is five colours (see `references/components.md`). To match a brand,
swap the three hex values in the template and examples; nothing else depends
on them.

## Working files

Put the `.dot` next to a copy of the icons you use, because `image=` paths
resolve from the render's working directory:

```
my-diagram/
├── my_diagram.dot
└── assets/          # the icon PNGs you use, copied from this skill
```

Start from `assets/template.dot`, which has the graph header, the canvas node
and the section comments already in place.

## The coordinate contract

- **Canvas 1672 x 941 points.** Exactly 16:9, so the export drops onto a slide
  with no letterboxing. Keep it unless asked otherwise; if you change it, keep
  16:9 and update the `canvas` node and `viewport` together.
- **`pos="x,y!"` with y measured up from the bottom.** The trailing `!` pins
  the node. When reading a rendered image, y from the top converts as
  `941 - y`.
- **`width`/`height` are inches: intended pixels / 72.** 240pt wide is
  `width="3.3333"`. Always pair them with `fixedsize="true"` and `margin="0"`,
  or the node grows around its content and your geometry drifts.
- **Declaration order is paint order**, helped by
  `outputorder="nodesfirst"`. Panels first, then cards, then icons, then text,
  then edges.
- A `shape="plain"` text node **centres** on its `pos`. A `shape="box"`
  centres too, so its edges are `pos ± width/2` and `pos ± height/2`. Write
  those edge numbers down as you go - almost every placement decision is
  "where is the neighbouring edge".

## Build a diagram

### 1. Settle the content before touching coordinates

Work out the stages, what flows between them, and which two or three things
the reader should notice first. Then choose a structure: a single left-to-right
band for a linear pipeline, stacked bands when there is a parallel branch or a
second phase, a full-width band underneath for a stage that needs more room
than the others.

Ask about anything that changes the composition rather than guessing - a
missing stage is far more expensive to insert later than to include now.
Details like exact labels and example values can be filled in with sensible
placeholders and corrected on review.

### 2. Measure every label, then compute the boxes

This is the step that makes the difference, so do it before writing geometry
rather than after a disappointing render:

```bash
python scripts/measure_text.py --size 24.5 --bold "Selected Value Sets"
python scripts/measure_text.py --size 15.5 --fits 300 "Kept value sets from three code systems"
```

`--fits` reports the padding left on each side and flags an overflow. Batch the
whole diagram's labels through `--batch` in one call and you will know every
minimum card width before you place anything.

Text has no wrapping and no overflow warning here, so an unmeasured label is a
guess. When one does not fit, the options in order of preference are: widen the
card, drop the font one step within the scale in `references/components.md`, or
split the text across two nodes. Renaming the thing to something shorter is
often the right answer too.

Then place content by arithmetic, not by feel. For each panel write down its x
and y range, subtract the content widths, and split the remainder as padding.
Keep left and right padding equal within a panel, and keep the gaps between
panels equal to each other.

### 3. Assemble from the recipes

Read `references/components.md` for the panel, card, header band, pill, list,
icon-group and code-sample blocks, with the arithmetic that keeps each one
consistent. Read `references/edges.md` before writing any connector - the
spline format has a strict point count and a specific way of making rounded
corners. Read `references/icons.md` to choose an icon and get its aspect ratio
right.

Name nodes for what they are (`expected_card`, `metrics_header_label`), not for
where they sit. These files get edited by hand for years and a name like
`left_box_2` becomes a lie the first time something moves.

### 4. Render and actually look at it

```bash
python scripts/render.py my_diagram.dot
```

You get `my_diagram.png` (1x), `my_diagram_2x.png` and `my_diagram.svg`. The
SVG carries the text as outlines, so it opens anywhere without the font
installed.

Then read the PNG back and inspect it, because this is where the remaining
mistakes are:

```bash
# Margins and the gaps between panels, as numbers
python scripts/inspect_layout.py my_diagram_2x.png --gutters

# A horizontal connector fills a gutter; ignore its rows to see the real gap
python scripts/inspect_layout.py my_diagram_2x.png --gutters --skip-rows 395,425

# Full-resolution crop of one card, with y measured down from the top
python scripts/inspect_layout.py my_diagram_2x.png --crop 1060,265,1240,445 --out card.png
```

View the crop. A full-width render scaled into a chat window hides a label
touching a border, a header band 5pt taller than its neighbour, and a
connector tip landing in empty space. Check each card you built and each
connector endpoint at least once.

Things worth a second look every time: are the outer margins equal; are the
inter-panel gaps equal; does every card have visible padding inside its
border; do sibling cards share a header height; does one flow line run at a
consistent y.

## Editing an existing diagram

These sources are made to be edited, and most requests are edits. Change
`label` for text, `fillcolor`/`color`/`penwidth` for appearance, `pos` to move
something.

Re-measure after any text change. A longer label can overflow a card that
previously fit, and if the label is left-aligned by an x offset - band titles
especially - its x must shift by half the width delta or it drifts out of
alignment with its siblings.

To move a group, let the script do the arithmetic:

```bash
python scripts/shift_nodes.py my_diagram.dot --prefix sql_ --dx 20 --dry-run
python scripts/shift_nodes.py my_diagram.dot --prefix extraction_:-1 --prefix search_:10
```

Edges wholly inside one group move with it. Edges whose endpoints move by
different amounts get listed for you to reroute by hand, since their control
points no longer describe a sensible path.

When you remove something, check what its absence leaves behind. A deleted card
can leave a hole that needs the neighbours re-spaced, and a deleted node can
orphan an edge that pointed at it - re-aim that edge at whatever now receives
the flow rather than deleting it, unless the flow itself is gone.

## Report honestly

Say which numbers you measured and which you chose. When a request cannot be
satisfied at the current canvas size - "space these out more" when the drawing
already runs edge to edge - say so, do the most you can within the margins, and
name the constraint. Silently shrinking the margins to 2pt looks like a bug.

Flag any judgement call you made beyond the literal request: a colour changed
for consistency, an example value picked to make a point, a connector left out
because its route would have crossed the diagram. Those are exactly the choices
the reviewer will want to overrule.

## Worked examples

Two complete diagrams built this way are in `references/`:

- `search_pipeline.dot` - a five-stage pipeline with a nested
  two-approach panel, code cards, a forked source feeding both approaches, a
  merged trunk, and a syntax-coloured SQL sample.
- `evaluation_flow.dot` - three panels over two bands: a data model, a
  selection step built from pill rows, and an evaluation flow with a fork, a
  join and a metrics table.

Read the one closer to what you are building. They are the best answer to "how
much padding is right" because every number in them survived review.
