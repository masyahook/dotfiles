---
name: rule
description: >
  Records the user's code and PR preferences as general rules in a ruleset
  file. Use when a user message contains "/rule" (at the start or at the
  end, e.g. "...separate benchmark and inference config /rule"), or when the
  user says "remember this as a rule", "add this to my PR rules", or similar.
  Also use to read the ruleset when reviewing a PR or writing code for this
  user, so the work follows their recorded taste.
---

# PR Preference Rules

The ruleset lives in `rules.md` next to this file:
`~/.claude-personal/skills/rule/rules.md`. It is the source of truth for the
user's taste in code and PRs, and a future reviewer agent will be built from
it. Keep it clean: general rules, grouped by topic, no duplicates.

## When a message contains `/rule`

The message is usually a PR comment or a request for a change. Do two things:

1. **Do the work the comment asks for** (if it asks for any — e.g. "stage a
   GitHub issue", "fix this"). The `/rule` tag does not replace the request.
2. **Update the ruleset** with the preference behind the comment.

### How to turn a comment into a rule

The comment is a specific case. The rule is the general principle behind it.
Ask: "what would the user say about a *different* PR that has the same
problem?"

Example comment:
> stage another github issue - I want to have more nested config, i.e. have
> clear separation what is used for benchmarking and what is used for the
> production / inference run /rule

Bad rule (tied to this repo): "Split benchmark config from inference
config."

Good rule: "Config structure mirrors code structure: a parameter used by one
code path lives in that path's sub-section; only shared parameters sit at
the top level."

### Rule-writing requirements

- **Repo-agnostic.** The rule must apply to any repo and any module. Never
  name this repo's modules, features, run modes, files, or domain terms
  (e.g. no "benchmarking", "inference run", "trainer"). Use generic words:
  "code path", "module", "component", "caller", "consumer".
- **Concise.** Title is a short imperative. Body is one sentence, two at
  most.
- **Precise.** State a checkable condition, not a vibe. "Keep config clean"
  is useless; "a parameter used by one code path lives in that path's
  sub-section" can be checked against a diff.
- The repo-specific detail belongs only in the **Examples** line (the
  user's original comment), never in the title, body, or **Look for**.

### Steps

1. Read `rules.md` in full.
2. Check if an existing rule already covers this preference.
   - Same idea → strengthen or sharpen that rule, and add the new comment
     as another example. Do not add a duplicate.
   - Contradicts an existing rule → ask the user which one wins, then
     update or remove the old one.
   - New idea → add a new rule under the best-fitting section. Create a new
     section only if none fits.
3. Write each rule in this format:

   ```markdown
   ### <Short imperative title>
   <1-2 sentences: the general, repo-agnostic principle.>

   - **Look for:** <generic, checkable signal a reviewer flags in a diff>
   - **Examples:**
     - "<the user's original comment, lightly trimmed>" (YYYY-MM-DD)
   ```

4. Tell the user, in one or two lines, the rule you added or changed, so
   they can correct the wording.

If the comment is ambiguous (you cannot tell the general principle), ask one
short question before writing the rule.

## When reviewing a PR or writing code for this user

Read `rules.md` and check the work against every rule's **Look for** line.
When you flag something, name the rule title so the user can see which
preference it came from.
