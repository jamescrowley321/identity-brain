---
name: identity-brain site
status: final
updated: 2026-12-08
sources:
  - docs/how-the-brain-works.md
  - docs/index.md
  - README.md
  - site/src/pages/index.tsx
  - site/sidebars.ts
design: ./DESIGN.md
---

# identity-brain site — Experience

How the published site (jamescrowley321.github.io/identity-brain), the README and the docs
index behave and are organised. Visual identity lives in [DESIGN.md](DESIGN.md); where a
mockup and this file disagree, this file wins.

## Foundation

- **What it is.** The front door of James's planning hub: the one place a multi-repo identity
  program is planned from, and a worked example of running software work through an "AI
  brain" (a hub repository that agents are opened in).
- **Audiences, in priority order (James, 2026-12-08).**
  1. **James**, using it as his planning hub: orient, find the plan for a track, jump to where
     the live state is.
  2. **Someone learning the pattern**: a developer who wants to run their own work through an
     AI brain and needs the ideas, not this program's details.
  3. Agents. [ASSUMPTION] They keep `AGENTS.md`, `llms.txt` and `workspace.yml`; the site is
     not redesigned for them, but must not break those.
- **Form factor.** Web, desktop first. [ASSUMPTION] It's read at a desk next to a terminal;
  mobile only has to stay readable.
- **UI system.** Docusaurus 3 classic theme (existing `site/`), extended with custom pages
  and components. Nothing is replaced.
- **Static by design.** The site is a static GitHub Pages build. It never shows live status
  (that would recreate the retired markdown tracker). Where James needs live state, the site
  links to the system that holds it: GitHub issue and PR searches, and the local
  `resume-brain` task list.

## Information Architecture

The site is reorganised around **concepts first, program second, reference last**.

| Area | Surface | Holds | Replaces |
|---|---|---|---|
| Home | `/` | The idea of an AI brain, abstractly: what it is, the principles it runs on, the concept map, and two doors (run the program / learn the pattern) | The current landing page and its claim-vs-measured audit |
| Planning desk | `/desk` (new page) | James's working links: per-track plan and issue searches, open PRs across the repos, `status.md`, the local task list | Nothing; new. Public, links only (James, 2026-12-08) |
| Concepts | `/docs/concepts/*` (new) | One short page per idea of the brain pattern (list below), each written generally, then "how identity-brain does it" with links | The concept material now scattered through `how-the-brain-works`, `workspace-layout`, `ralph-loop-process`, `review-process` |
| The program | `/docs/roadmap` and the track pages | The four tracks, what each is for, where its issues live | Unchanged content; moves under one sidebar group |
| How work gets done | Workspace layout, loops, review, skills | The operational detail behind the concepts | Stays, linked from each concept |
| Identity domain | Existing domain docs | Provider, RBAC, OIDC research | Unchanged; collapsed by default |
| Governed brain | Existing research docs | The research track | Unchanged; collapsed |
| Record | Re-grounding design, citation audit, efficiency audit, design docs | History and evidence | Moves here from the homepage and the top of the sidebar; collapsed |

### The concepts (one page each)

Proposed set; each page is about 1 screen and answers *what it is · why it exists · how
identity-brain does it · where to look*.

| Concept | One line |
|---|---|
| The hub | One repository holds the plan; the code repositories are cloned inside it, so one agent session sees both |
| Plan, not status | The hub holds the *why* and the decomposition; status lives only in the issue tracker |
| Ground truth | Source and live systems outrank documents; documents carry a verified date |
| Tracks | Independent streams of work that don't gate each other |
| From idea to issue | Decision → epic → issues in the repo that does the work, mapped once |
| Worktrees | Every change happens on its own branch in its own folder; primary checkouts stay clean |
| Loops | Autonomous agents work a queue of issues and open pull requests |
| Fresh-context review | Reviewers that never saw the implementation |
| The human merge | Agents propose; a person merges |
| Skills | Reusable, harness-neutral procedures the brain carries for every agent |
| Resuming | Rebuilding "where was I" from live state, not memory |
| Retiring | Old artifacts leave the tree but stay recoverable from history |

[ASSUMPTION] This list is a proposal for James to cut or extend. [NOTE FOR UX] Possible
merges: Worktrees into The hub; Retiring into Ground truth.

### Sidebar

```text
Start here
  What a brain is            (home of the concepts)
  How the brain works        (existing page, trimmed to the end-to-end walk-through)
Concepts                     (expanded)
  The hub · Plan, not status · Ground truth · Tracks · From idea to issue · Worktrees
  Loops · Fresh-context review · The human merge · Skills · Resuming · Retiring
The program                  (expanded)
  Program map · System architecture · What you can build · Providers · Glossary
How work gets done           (collapsed)
Identity domain              (collapsed)
Governed brain               (collapsed)
Record                       (collapsed: re-grounding, audits, design docs)
```

### Navbar

`Concepts` · `Program map` · `Planning desk` (`/desk`) · GitHub. [ASSUMPTION] The
"Governed brain" navbar item moves into the sidebar; it's a gated research track, not a
top-level destination.

## Home page

The home page is **abstract** (James, 2026-12-08): it explains the idea of an AI brain, not
this program's state. No links to issues or PRs, no track details, no metrics or audits.

Mockup: [mockups/key-home.html](mockups/key-home.html) (this file wins where they differ).

Order on the page:

1. **Hero.** Title "identity-brain". One sentence on the idea: *a brain is one repository
   that holds the plan, the rules and the agents' tools for work spread across many
   repositories, so a person and their agents think from the same place.* A second, smaller
   line: *this one plans a multi-repo identity platform.*
2. **Principles.** Four to six short statements of what makes it work, each a link to its
   concept page, e.g. "The plan lives in one place; the code stays where it belongs",
   "Status lives in the tracker, never in documents", "The tree outranks the document",
   "Agents propose; a person merges". [ASSUMPTION] Final wording is drawn from the concept
   pages.
3. **The concept map.** A diagram of the brain as a system: the hub, the repositories inside
   it, the tracker, sessions and loops working in worktrees, fresh-context review, the human
   merge. Every node links to its concept page.
4. **Two doors.** "See it planning a real program" (→ program map) and "Build your own brain"
   (→ concepts, starting with The hub).
5. **Footer.** One line for agents (`AGENTS.md`, `llms.txt`) and one link to the planning
   desk.

```text
┌──────────────────────────────────────────────────────────────┐
│ identity-brain                                               │
│ One repository that holds the plan, the rules and the        │
│ agents' tools for work spread across many repositories.      │
│ This one plans a multi-repo identity platform.               │
├──────────────────────────────────────────────────────────────┤
│ The plan lives in one place ▸   Status lives in the tracker ▸│
│ The tree outranks the doc ▸     Agents propose, people merge ▸│
├──────────────────────────────────────────────────────────────┤
│        [ concept map: hub ◎ repos, tracker, sessions/loops,  │
│          worktrees, review, human merge — every node linked ]│
├──────────────────────────────────────────────────────────────┤
│ [ See it planning a real program → ] [ Build your own brain → ]│
└──────────────────────────────────────────────────────────────┘
```

## Planning desk

A separate page, `/desk`, for James. It holds only links. It never shows counts or status.

- per track: its program-map section and a GitHub issue search for that track's repositories
- open PRs across the four repositories (one GitHub search)
- `status.md` (artifact → issue map)
- the local task list (`resume-brain`, `http://127.0.0.1:8765/`), marked "local only"

## Voice and Tone

- Plain and direct. Short sentences; explain an idea before naming it.
- Concept pages speak generally first ("a brain…"), then concretely ("here, …").
- Use "I" only on the home hero and program pages, where it's James's hub. [ASSUMPTION]
- No internal code families (AGENTS.md *Naming*). Work is `repo#N`.
- Dates on anything that ages; no status words on any page.

## Component Patterns

| Component | Behaviour |
|---|---|
| Concept map | Static SVG or Mermaid; each node is a link. Hover/focus shows a one-line definition. Works without JavaScript as a linked list below the diagram |
| Concept page header | Title, one-line definition, then the four fixed sections (what · why · how here · where to look) |
| Desk link | Label, destination, and an "external"/"local only" marker. Never shows a count or status |
| Door card | Title, one sentence, one link |

## State Patterns

- **Static content only.** No loading, empty or error states on the site itself.
- **Local-only links** (the task list) are marked as such, so a visitor who clicks one
  understands why it doesn't load for them.
- **Stale pages:** a page whose `last_verified` is over 60 days old shows its date
  prominently. [ASSUMPTION] Mirrors the new `stale` check in `check_hub.py`.

## Interaction Primitives

Links and the sidebar only. No search beyond Docusaurus's default. [ASSUMPTION]

## Accessibility Floor

- The concept map has a text equivalent (the linked list) and every node is keyboard
  reachable.
- Colour never carries meaning alone (track colours also carry labels).
- Contrast per DESIGN.md tokens, AA minimum.

## Key Flows

### James starts his morning

1. James opens the site from a bookmark.
2. He clicks "Planning desk" in the navbar and picks "Library ▸ issues".
3. GitHub opens with the library's open issues; he chooses one.
4. **Climax:** he's at the right issue in two clicks, without a document claiming to know
   its status.
5. He opens the program map section for the track when he needs the *why*.

### Priya wants her own brain

Priya runs three services with Claude Code and keeps losing track of plans across repos.

1. A post links her to the home page. The hero tells her what a brain is in one sentence.
2. The principles and the concept map show the whole idea at a glance, with nothing about
   identity in the way; she clicks "Status lives in the tracker".
3. The page explains the idea in general terms, then how identity-brain does it, with a link
   to `status.md`.
4. She follows "Next concept" through The hub and Worktrees.
5. **Climax:** she can describe the pattern without knowing anything about identity, and
   knows which files to copy (`AGENTS.md`, the layout, the skills).

## Beyond the site: README and docs

James asked for these too (2026-12-08). Same IA, applied:

- **README.md.** Lead with what a brain is and why, then the concept list (linked to the
  site), then the program in one table, then setup. The audit-style history and the
  "formerly identity-stack-planning" note move down. [ASSUMPTION]
- **docs/index.md.** Rewritten as the "What a brain is" start page that heads the concepts.
- **how-the-brain-works.md.** Trimmed to the end-to-end walk-through. Its "why it exists",
  "where truth lives" and "skills" sections move into concept pages.
- **llms.txt / workspace.yml.** Updated to list the concept pages; structure otherwise
  unchanged.
- **Docusaurus config.** Title and tagline change from "Identity Stack Brain / The planning
  repo for a multi-repo identity platform" to match the new hero. [ASSUMPTION]

## Open questions

None blocking. Concept-page wording and the principles' final phrasing are left to the build.
