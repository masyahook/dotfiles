# Component recipes

Copy a block, change the `pos`, `width`, `height` and label, keep everything
else. Each recipe states the arithmetic that keeps it looking right, because
the numbers are related to each other, not arbitrary.

Contents:
- [Palette and type scale](#palette-and-type-scale)
- [Tool panel](#tool-panel)
- [Section title band](#section-title-band)
- [Titled card with a header band](#titled-card-with-a-header-band)
- [Left-aligned list inside a card](#left-aligned-list-inside-a-card)
- [Label / value table](#label--value-table)
- [Pill](#pill)
- [Free-standing icon group](#free-standing-icon-group)
- [Icon inside a box](#icon-inside-a-box)
- [Syntax-coloured code sample](#syntax-coloured-code-sample)
- [Nested inner panel](#nested-inner-panel)

## Palette and type scale

| Role | Hex |
| --- | --- |
| Navy, primary | `#1B2B4B` |
| Blue, accent | `#2F6FE4` |
| Light gray, panel fill | `#F1F4F8` |
| White, card fill | `#FFFFFF` |
| Black, body text | `#000000` |

Keep to these five. The navy and blue carry all the meaning: use navy for
structure, headings, outlines and connectors, and blue for the one or two
things in each region you want the eye to land on. When a diagram has parallel
branches, giving each branch its own shade is a cheap way to make them
distinguishable without inventing new colours.

Sizes that work at 1672x941. Fitting a whole extra size between two of these
usually means the layout is too crowded rather than that you need a new size.

| Use | Size | Face |
| --- | --- | --- |
| Diagram-level title | 29.5 | Bold |
| Panel title | 22 - 26 | Bold |
| Section band title | 25 | Bold |
| Element heading | 17 - 19 | Bold |
| Card header | 13 - 15 | Bold |
| Body and captions | 13 - 17.5 | Regular |
| Code values | 12.5 - 14.5 | Regular |

`fontname="Helvetica Neue Bold"` and `fontname="Helvetica Neue"` are separate
families here, not one family with a weight. Inside an HTML-like label, `<B>`
works and picks up the bold face.

## Tool panel

The gray rounded rectangle that groups one stage of a workflow. Declare panels
before anything that sits on them so they paint underneath.

```
  my_panel [shape="box", label="", pos="560,747.5!", width="8.6111", height="4.375",
            fixedsize="true", margin="0", style="rounded,filled",
            fillcolor="#F1F4F8", color="#1B2B4B", penwidth="1.7"];
  my_panel_title [shape="plain", pos="560,868!", label="Panel Title",
                  fontname="Helvetica Neue Bold", fontsize="24.5", fontcolor="#1B2B4B"];
```

The title is centred on the panel's x and sits about 20-25pt below its top
edge. Aim for 25-45pt of padding between the panel border and the nearest
content, and keep the left and right paddings equal - unequal side padding is
the most visible flaw in a panel, far more noticeable than the absolute amount.

## Section title band

A full-width coloured strip for naming a branch inside a panel. Two nodes: a
rounded box for the shape, then a square box covering its lower half so only
the top corners stay round and the band sits flush against the content below.

```
  band [shape="box", label="", pos="825,397!", width="10.66667", height="0.59722",
        fixedsize="true", margin="0", style="rounded,filled",
        fillcolor="#2F6FE4", color="#2F6FE4", penwidth="0"];
  band_lower [shape="box", label="", pos="825,385!", width="10.66667", height="0.26389",
              fixedsize="true", margin="0", style="filled",
              fillcolor="#2F6FE4", color="#2F6FE4", penwidth="0"];
  band_title [shape="plain", pos="693.4,396.75!", label="Approach 2: Agentic BFS graph search",
              fontname="Helvetica Neue Bold", fontsize="25", fontcolor="#FFFFFF"];
```

Band titles are usually left-aligned across sibling bands rather than centred.
A `shape="plain"` node centres on its `pos`, so to keep two bands' titles
flush left you set each title's x to `left_edge + width/2` using the measured
width. When you edit such a title later, its width changes and you must shift
x by half the width delta or it drifts. This is the single most common
regression when editing these diagrams.

## Titled card with a header band

The workhorse: a white card with a coloured caption bar. Same
rounded-plus-square trick as the section band.

```
  card [shape="box", label="", pos="455,750!", width="3.8889", height="2.2222",
        fixedsize="true", margin="0", style="rounded,filled",
        fillcolor="#FFFFFF", color="#1B2B4B", penwidth="1.2"];
  card_header [shape="box", label="", pos="455,811!", width="3.8889", height="0.5278",
               fixedsize="true", margin="0", style="rounded,filled",
               fillcolor="#1B2B4B", color="#1B2B4B", penwidth="0"];
  card_header_square [shape="box", label="", pos="455,801.5!", width="3.8889",
                      height="0.2639", fixedsize="true", margin="0", style="filled",
                      fillcolor="#1B2B4B", color="#1B2B4B", penwidth="0"];
  card_header_label [shape="plain", pos="455,812!", label="Value set",
                     fontname="Helvetica Neue Bold", fontsize="15", fontcolor="#FFFFFF"];
```

Given a card whose top edge is `T` and a header of height `H`:

- header centre y = `T - H/2`
- square centre y = `T - 3H/4`, square height = `H/2`
- header label y = header centre **+ 1**, a hair above centre because that is
  where text optically sits
- the header's width equals the card's, so it sits flush on the border

Match sibling cards' header heights. Two cards side by side with 38pt and 43pt
headers look like a mistake even when nothing overlaps.

## Left-aligned list inside a card

For lists of short, uneven strings - codes, IDs, field names. Centring each
line individually makes a ragged column, so use one HTML-like table with
`ALIGN="LEFT"`: every row shares the widest row's column width, so the text
left-aligns while the block as a whole stays centred in the card.

```
  codes [shape="plain", pos="730,731!", fontname="Helvetica Neue", fontsize="14.5",
         fontcolor="#000000", label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0"
         CELLPADDING="0"><TR><TD ALIGN="LEFT" HEIGHT="22">E10</TD></TR><TR><TD
         ALIGN="LEFT" HEIGHT="22">E10.9</TD></TR><TR><TD ALIGN="LEFT"
         HEIGHT="22">E10.65</TD></TR><TR><TD ALIGN="LEFT"
         HEIGHT="22">...</TD></TR></TABLE>>];
```

Write the label on one line in the real file; it is wrapped here for reading.

`HEIGHT` on a `TD` sets the row pitch, which is what lets you place the block
by arithmetic: a table of `n` rows of `h` is `n*h` tall, centred on its `pos`.
To centre it in the space between the header bottom `B` and the card bottom
`C`, set `pos` y to `C + (B - C)/2`. Use 20-22 for 14-14.5pt text; below about
19 Graphviz ignores you and uses the natural line height.

End the list with a `...` row when the real list is longer. It signals
"illustrative sample" without a caption.

## Label / value table

Two columns, regular labels and bold coloured values, for metadata blocks.

```
  rows [shape="plain", pos="455,731!", fontname="Helvetica Neue", fontsize="14",
        fontcolor="#000000", label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0"
        CELLPADDING="0"><TR><TD ALIGN="LEFT" HEIGHT="28">Name</TD><TD
        WIDTH="16"></TD><TD ALIGN="LEFT"><FONT COLOR="#1B2B4B"><B>Type 1
        diabetes</B></FONT></TD></TR></TABLE>></TABLE>>];
```

An empty `<TD WIDTH="16">` in the first row sets the gutter for every row.
Measure the widest label and the widest value separately, add the gutter, and
that sum plus 2x your padding is the minimum card width.

## Pill

A rounded solid chip for a named value - a code system, a decision, a tag.

```
  pill [shape="box", label="", pos="1165,788!", width="2.0833", height="0.6111",
        fixedsize="true", margin="0", style="rounded,filled",
        fillcolor="#2F6FE4", color="#2F6FE4", penwidth="1.1"];
  pill_label [shape="plain", pos="1165,789!", label="ICD10CM",
              fontname="Helvetica Neue Bold", fontsize="17", fontcolor="#FFFFFF"];
```

Label y = pill y + 1. Give every pill in a group the same width, sized to the
widest label plus about 25pt each side, rather than letting each hug its own
text - a row of equal pills reads as a set.

For a hollow pill, swap to `fillcolor="#FFFFFF"` with a coloured `color` and a
matching `fontcolor`.

## Free-standing icon group

An input or output that sits on the canvas with no panel, to mark it as outside
the system being described.

```
  thing_icon [shape="none", label="", pos="118,762!", width="1.6667", height="1.8333",
              fixedsize="true", margin="0", image="<icons>/database.png",
              imagescale="both"];
  thing_heading [shape="plain", pos="118,660!", label="VSAC",
                 fontname="Helvetica Neue Bold", fontsize="24", fontcolor="#1B2B4B"];
  thing_caption_1 [shape="plain", pos="118,626!", label="Value Set",
                   fontname="Helvetica Neue", fontsize="15", fontcolor="#000000"];
  thing_caption_2 [shape="plain", pos="118,604!", label="Authority Center",
                   fontname="Helvetica Neue", fontsize="15", fontcolor="#000000"];
```

Icon, then heading about 20-25pt below the icon's bottom edge, then captions on
21-22pt line pitch. Break the caption where the two lines come out closest in
width; a long line over a two-word line looks unbalanced.

Graphviz has no text wrapping for positioned labels, so multi-line text is
always separate nodes (or an HTML-like table). Numbering them `_1`, `_2` keeps
that obvious when you edit later.

## Icon inside a box

Set the icon's `width`/`height` to the source PNG's aspect ratio or it
stretches. `python -c "from PIL import Image; print(Image.open('x.png').size)"`
gives you the ratio. Vertically centre the icon on the mean of the box's
content rows so it reads as belonging to them.

## Syntax-coloured code sample

```
  sql [shape=plain, pos="1379,289!", fontname="Helvetica Neue", fontsize=12.5,
       fontcolor="#000000", label=<<TABLE BORDER="0" CELLBORDER="0" CELLSPACING="0"
       CELLPADDING="0"><TR><TD ALIGN="LEFT" HEIGHT="18"><FONT
       COLOR="#2F6FE4"><B>SELECT</B></FONT>&#160;person_id</TD></TR></TABLE>>];
```

`&#160;` is a non-breaking space; plain spaces at a cell edge get collapsed.
Keywords in the accent blue bold, everything else black regular.

## Nested inner panel

To subdivide a tool panel, put a white panel inside the gray one, inset by
about 11pt on each side, and give it a section title band along its top edge.
Two such panels stacked is how one panel shows two parallel approaches. Cards
inside the white panel stay white with coloured borders rather than becoming
gray, so the nesting stays legible at two levels rather than three.
