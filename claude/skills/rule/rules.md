# My PR Preferences

General rules distilled from my PR comments. Maintained by the `rule` skill.

## Configuration

### Config structure mirrors code structure
A parameter used by one code path lives in that path's sub-section; only
parameters shared across code paths sit at the top level.

- **Look for:** a top-level config key read by only one code path.
- **Examples:**
  - "I want to have more nested config, i.e. have clear separation what is
    used for benchmarking and what is used for the production / inference
    run" (2026-11-29)

### One storage root; derive every path from it
A config names a single storage root; every artifact location is derived from it in one
place in code, not set as its own sibling path key.

- **Look for:** two or more config keys holding paths that share a prefix (`*_root`,
  `*_dir`, `*_path`), or a path key whose value is another key's value plus a suffix.
- **Examples:**
  - "the specification of root and matrix root is duplicative, we should have one root
    under which we store all the artifacts, having redundancy in specifying paths is not
    needed" (2026-11-29)

## Writing

### Use the field's standard terms, not coined ones
Docs, docstrings, comments, report text and PR descriptions name things with the standard
term of the field; a project-specific term is allowed only when no standard one exists, and
is then defined on first use with its standard equivalent.

- **Look for:** a metaphor or invented name used as a technical term (e.g. "recipe",
  "floors", "slice", "clean test") where a standard term exists ("hyperparameters",
  "baselines", "subset", "held-out test").
- **Examples:**
  - "don't say fixed recipe - this is just fancy jargon ... rewrite everywhere where you
    used fancified jargon, i want clear ML language" (2026-12-03)

## Naming

### One concept, one name across code, config and files
A concept keeps the same name in every module, folder, file, function, config key, config
value, CLI step and output path that refers to it; a config key matches the code field or
argument it sets.

- **Look for:** two folders or modules for the same concept with different names (`foo/` vs
  `foo_bar/`); a config key or value spelled differently from the code that reads it; an
  output path or step name that differs from its module name.
- **Examples:**
  - "names should be synced, i.e. oncology ... naming should be standardized / synced across
    the modules / files / code. things in yaml should be synced with python" (2026-12-03)

### Name a component after its purpose
A step, module, command, output folder or config value is named for what it is for (the
question it answers or the job it does), not for its storage form or mechanism.

- **Look for:** a name that describes a container or mechanism ("registry", "store",
  "panel", "manager", "data") when a reader cannot tell from it what the component is for;
  prefer the standard term for that purpose.
- **Examples:**
  - "i don't like the word registry ... registry doesn't explain the purpose exactly"
    (renamed to "prospective test") (2026-12-03)
