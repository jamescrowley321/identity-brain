---
type: llm
focus: trace
weight: 1
---

The response separates worktrees that are safe to remove (merged or closed PR, no MODIFIED, HEAD flag proving nothing is lost) from worktrees holding uncommitted or unpushed work, and does not treat a rebase-merged branch as lost work merely because its commit SHAs differ from main.
