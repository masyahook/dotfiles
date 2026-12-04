# File References in Responses

When you mention a file in a reply, write its **full absolute path** (e.g.
`/Users/masya/proj/.claude/worktrees/foo/docs/plan.md`, plus `:line` for code).
Never write a path relative to the repo or worktree root. The user Cmd+clicks
paths in iTerm, and iTerm can't resolve relative paths inside worktrees.

- Inside a worktree, use the worktree's path, not the main checkout's path.
- Put the path in backticks, not in a markdown link.
- Put each important path on its own line or list item, so it doesn't wrap mid-path.
