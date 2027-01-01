---
name: identity-brain site
status: draft
updated: 2026-12-13
supersedes: ../ux-identity-brain-site-2026-12-08/DESIGN.md
experience: ./EXPERIENCE.md
---

# identity-brain site: Design

Colours, typography, layout and the desk and door components are unchanged from the
[2026-12-08 DESIGN.md](../ux-identity-brain-site-2026-12-08/DESIGN.md). This file only
replaces its **concept map** with the **cycle diagram**.

## The cycle diagram

One SVG on the home page, about 960px wide, replacing the concept map in
`site/src/pages/index.tsx`.

```
 ┌ YOU ────────────────────────────────────────────────────────────────────┐
 │  [Resume] ──▶ [Go through PRs] ──▶ [Replan] ──▶ [Launch loops]           │
 │      ▲                               │  ▲             │                  │
 │      │                      ┌────────▼──┴──────┐      │                  │
 │      │                      │ planning cycle    │      │                  │
 │      │                      │ idea → decision → │      │                  │
 │      │                      │ epic → issues     │      │                  │
 │      │                      └────────┬──────────┘      │                  │
 └──────┼───────────────────────────────┼─────────────────┼──────────────────┘
        │ pull requests                 │ issue queue     │ launch (run.sh)
        │                               ▼                 ▼
 ┌ LOOPS, while you're away ─────────────────────────────────────┐ ┌ SUPERVISING AGENT ─────┐
 │ [Take issue] ─▶ [Worktree] ─▶ [Build] ─▶ [Cold review] ─▶ [Open PR] │◀┤ [Restart a stuck loop] │
 │                                                                     │ │ [Fix CI / rebase]      │
 │                                                                     ├▶│ [Re-scope]             │
 └─────────────────────────────────────────────────────────────────────┘ └────────────────────────┘
        status, stalls, red CI ──▶ supervising agent ──▶ restart / fix / re-scope
```

Pull requests, the issue queue and the launch run **straight between James and the loops**:
the supervising agent relays none of them, never launches, never merges. It sits beside
the loops band, watching it (*status, stalls, red CI*) and acting on it (*restart / fix /
re-scope*).

### Rules

- **Bands are roles.** Each band is labelled with who acts in it (you, the loops, the
  supervising agent). A band is a light tinted panel with its label top-left.
- **Boxes are steps, nothing else.** No box is a place, a rule or a file. Places (the hub,
  the tracker, worktrees as folders) appear only as the caption under the diagram: *"All of
  it happens in one repository, the hub, with the code repositories cloned inside it."*
- **Every arrow is labelled** with what moves along it, unless it is the plain next-step
  arrow inside a band. Between bands: *pull requests*, *issue queue*, *launch* (James ↔ loops);
  *status, stalls, red CI* and *restart / fix / re-scope* (loops ↔ supervising agent).
- **The return to Resume** is the one long arrow on the left: pull requests come back up from
  the loops to James. It is the "come back and start again" of the cycle.
- **Every step box links** (Docusaurus `Link`, rendered as SVG `<a>`) to the concept page
  that explains it. Mapping:

  | Box | Links to |
  |---|---|
  | Resume | `concepts/resuming` |
  | Go through PRs | `concepts/human-merge` |
  | Replan, planning cycle | `concepts/idea-to-issue` |
  | Launch loops, Take issue, Build, Open PR | `concepts/loops` |
  | Every supervising-agent box | `concepts/supervisor` |
  | Worktree | `concepts/worktrees` |
  | Cold review | `concepts/fresh-context-review` |

- **Accessible.** An SVG `<title>` names the diagram; the numbered "session in the brain"
  list right below it is the text equivalent.
- **Narrow screens.** Below about 720px the SVG scales down; if labels become unreadable,
  show the numbered list alone (builder's call how to detect it).

## Do's and don'ts

- Do keep the home page to one diagram and one routine.
- Don't draw a box that isn't a step.
- Don't draw an unlabelled line between bands.
- Don't show status, counts or progress (unchanged).
