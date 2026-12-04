# Icons

`assets/icons/` holds ready-to-use PNGs recoloured to the skill palette, with
transparent backgrounds at four times their display size so they stay crisp in
the 2x export. Reference them from a `shape="none"` node:

```
  my_icon [shape="none", label="", pos="118,762!", width="1.6667", height="1.8333",
           fixedsize="true", margin="0", image="assets/database.png",
           imagescale="both"];
```

`image` is resolved relative to the **working directory of the render**, not
the .dot file. Copy the icons you use next to your .dot file, or pass an
absolute path. A wrong path produces a Graphviz warning and an empty node
rather than an error, and `scripts/render.py` prints those warnings so they do
not slip past you.

## Inventory

| File | Shows | Reads well as |
| --- | --- | --- |
| `document_heart.png` | Document with a heart | A protocol, a patient-facing document, clinical source material |
| `document_search.png` | Document with a magnifier | Parsing, extraction, screening, search over text |
| `brain_circuit.png` | Brain with circuit traces | A model, an encoder, anything learned |
| `database.png` | Database cylinder | A store, an index, a repository, a registry, an authority |
| `database` + `file-code` (`database_code.png`) | Cylinder with a code file | Query generation, code against a database |
| `bot.png` | Robot | An LLM step, an agent, a judge, a system under test |
| `bot_small_a.png`, `bot_small_b.png`, `bot_small_c.png` | Small robots | Parallel workers; three of them implies "several", not exactly three |
| `people_table.png` | People with a table | A cohort, a population, a result set of records |
| `graph_nodes.png` | Connected nodes | A graph, a hierarchy, an ontology, a network |

The name records what each was first used for, but pick by shape, not by name -
a cylinder works for any "authority" or "registry". That is cheaper than adding an icon, and it keeps the
attribution in `SOURCES.json` accurate.

## Aspect ratio

Set `width` and `height` to the PNG's own ratio or the icon stretches:

```bash
python -c "from PIL import Image; print(Image.open('assets/bot.png').size)"
```

Current ratios: `database` 0.91, `bot` 0.66,
`document_search` 1.04, `graph_nodes` 0.96, `people_table` 0.93.
Remember `width`/`height` are inches, so divide your intended pixel size by 72.

## Adding a new icon

Graphviz here cannot rasterise SVG - `image="something.svg"` warns and draws
nothing - so a new icon has to arrive as a PNG.

1. Take the outline from [Lucide](https://lucide.dev/), which is ISC-licensed
   and matches the stroke weight of the existing set. `stock-originals/` holds
   the unmodified SVGs already in use.
2. Recolour the stroke to `#1B2B4B`, or `#2F6FE4` for an accent element, and
   export at four times the display size on a transparent background.
3. Record the source URL and pinned revision in `assets/icons/SOURCES.json`
   and add a row to the inventory above. The attribution in the rendered
   package is only true if this stays current.

If no rasteriser is available, prefer composing the shape from native Graphviz
nodes. Many useful pictograms are a rounded rectangle, a circle or two, and a
line, and drawing them natively keeps the diagram a single self-contained
source file. Do not substitute a generated image - it breaks the guarantee that
every pictogram in these diagrams is traceable stock geometry.
