import type {ReactNode} from 'react';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import styles from './index.module.css';

/**
 * The home page explains the idea of an AI brain, abstractly. It deliberately carries no
 * program state: no issues, pull requests, metrics, audits or status. Those live in the
 * tracker; the planning desk (/desk) links to them.
 * Contract: _bmad-output/planning-artifacts/ux-designs/ux-identity-brain-site-2026-12-08/.
 */

type Concept = {id: string; name: string; line: string};

/** The twelve concept pages, in reading order. Also the concept map's text equivalent. */
const CONCEPTS: Concept[] = [
  {id: 'the-hub', name: 'The hub', line: 'One repository holds the plan; the code repositories are cloned inside it.'},
  {id: 'plan-not-status', name: 'Plan, not status', line: 'The hub holds the why and the decomposition; status lives only in the tracker.'},
  {id: 'ground-truth', name: 'Ground truth', line: 'Source and live systems outrank documents; documents carry the date they were checked.'},
  {id: 'tracks', name: 'Tracks', line: "Independent streams of work that don't gate each other."},
  {id: 'idea-to-issue', name: 'From idea to issue', line: 'Decision, then epic, then issues in the repository that does the work, mapped once.'},
  {id: 'worktrees', name: 'Worktrees', line: 'Every change on its own branch in its own folder; primary checkouts stay clean.'},
  {id: 'loops', name: 'Loops', line: 'Autonomous agents work a queue of issues and open pull requests.'},
  {id: 'fresh-context-review', name: 'Fresh-context review', line: 'Reviewers that never saw the implementation.'},
  {id: 'human-merge', name: 'The human merge', line: 'Agents propose; a person merges.'},
  {id: 'skills', name: 'Skills', line: 'Reusable procedures the brain carries for every agent, in any harness.'},
  {id: 'resuming', name: 'Resuming', line: '"Where was I" rebuilt from live state, not memory.'},
  {id: 'retiring', name: 'Retiring', line: 'Old artifacts leave the tree but stay recoverable from history.'},
];

const BY_ID = Object.fromEntries(CONCEPTS.map((c) => [c.id, c]));

const PRINCIPLES = [
  {
    to: 'the-hub',
    title: 'The plan lives in one place',
    body: 'The code stays in the repositories that own it, cloned inside the brain.',
  },
  {
    to: 'plan-not-status',
    title: 'Status lives in the tracker',
    body: 'Documents hold the why. Whether work is done lives in issues, and nowhere else.',
  },
  {
    to: 'ground-truth',
    title: 'The tree outranks the document',
    body: 'Source and live systems win; every document carries the date it was checked.',
  },
  {
    to: 'worktrees',
    title: 'Every change gets its own folder',
    body: 'Sessions and loops work on branches in worktrees; primary checkouts stay clean.',
  },
  {
    to: 'human-merge',
    title: 'Agents propose; a person merges',
    body: 'Loops open pull requests, reviewers read them cold, and a person decides.',
  },
  {
    to: 'resuming',
    title: 'Rebuild "where was I" from live state',
    body: 'Handoff notes and memory are leads to check, not facts to act on.',
  },
];

/* Concept map geometry. Five columns, three bands: what the hub holds, how work is
   planned, how work is done. Node ids are concept-page ids. */
const COL = [12, 200, 388, 576, 764];
const W = 164;
const H = 56;
const ROW = [20, 150, 280];

type MapNode = {id: string; x: number; y: number; w?: number; sub?: string; hub?: boolean};

const NODES: MapNode[] = [
  {id: 'resuming', x: COL[0], y: ROW[0]},
  {id: 'skills', x: COL[1], y: ROW[0]},
  {id: 'the-hub', x: COL[2], y: ROW[0], sub: 'plan · rules · repos inside', hub: true},
  {id: 'ground-truth', x: COL[3], y: ROW[0]},
  {id: 'retiring', x: COL[4], y: ROW[0]},
  {id: 'tracks', x: COL[0], y: ROW[1]},
  {id: 'idea-to-issue', x: COL[1], y: ROW[1]},
  {id: 'plan-not-status', x: COL[2], y: ROW[1], sub: 'the tracker'},
  {id: 'worktrees', x: COL[3], y: ROW[1]},
  {id: 'loops', x: COL[4], y: ROW[1], sub: 'and sessions'},
  {id: 'fresh-context-review', x: COL[4], y: ROW[2]},
  {id: 'human-merge', x: COL[3], y: ROW[2]},
];

const mid = (i: number) => COL[i] + W / 2;

/** [d, arrow?] — plain lines tie the hub band together; arrows show the flow of work. */
const EDGES: [string, boolean][] = [
  // the hub band
  [`M${COL[0] + W},${ROW[0] + H / 2} L${COL[1]},${ROW[0] + H / 2}`, false],
  [`M${COL[1] + W},${ROW[0] + H / 2} L${COL[2]},${ROW[0] + H / 2}`, false],
  [`M${COL[2] + W},${ROW[0] + H / 2} L${COL[3]},${ROW[0] + H / 2}`, false],
  [`M${COL[3] + W},${ROW[0] + H / 2} L${COL[4]},${ROW[0] + H / 2}`, false],
  // the hub holds the plan, and the worktrees
  [`M${mid(2) - 30},${ROW[0] + H} L${mid(1) + 20},${ROW[1]}`, true],
  [`M${mid(2) + 30},${ROW[0] + H} L${mid(3) - 20},${ROW[1]}`, true],
  // planning: tracks → idea to issue → tracker → worktrees → loops
  [`M${COL[0] + W},${ROW[1] + H / 2} L${COL[1] - 2},${ROW[1] + H / 2}`, true],
  [`M${COL[1] + W},${ROW[1] + H / 2} L${COL[2] - 2},${ROW[1] + H / 2}`, true],
  [`M${COL[2] + W},${ROW[1] + H / 2} L${COL[3] - 2},${ROW[1] + H / 2}`, true],
  [`M${COL[3] + W},${ROW[1] + H / 2} L${COL[4] - 2},${ROW[1] + H / 2}`, true],
  // doing: loops → review → merge → the issue closes in the tracker
  [`M${mid(4)},${ROW[1] + H} L${mid(4)},${ROW[2] - 2}`, true],
  [`M${COL[4]},${ROW[2] + H / 2} L${COL[3] + W + 2},${ROW[2] + H / 2}`, true],
  [`M${COL[3]},${ROW[2] + H / 2} L${mid(2)},${ROW[2] + H / 2} L${mid(2)},${ROW[1] + H + 2}`, true],
];

function ConceptMap(): ReactNode {
  return (
    <figure className={styles.map}>
      <svg
        viewBox="0 0 960 356"
        width="100%"
        role="group"
        aria-labelledby="concept-map-title"
        className={styles.mapSvg}>
        <title id="concept-map-title">
          Concept map of the brain: the hub and what it holds, how work is planned, and how
          work is done. Every box links to its concept page.
        </title>
        <defs>
          <marker
            id="concept-arrow"
            viewBox="0 0 10 10"
            refX="9"
            refY="5"
            markerWidth="7"
            markerHeight="7"
            orient="auto-start-reverse">
            <path d="M0,0 L10,5 L0,10 z" className={styles.arrowHead} />
          </marker>
        </defs>
        {EDGES.map(([d, arrow]) => (
          <path
            key={d}
            d={d}
            className={styles.edge}
            markerEnd={arrow ? 'url(#concept-arrow)' : undefined}
          />
        ))}
        <text x={mid(4) - 8} y={ROW[2] - 32} textAnchor="end" className={styles.edgeLabel}>
          pull request
        </text>
        <text x={mid(2) + 8} y={ROW[2] + 20} className={styles.edgeLabel}>
          the issue closes
        </text>
        {NODES.map((n) => {
          const c = BY_ID[n.id];
          const w = n.w ?? W;
          const cx = n.x + w / 2;
          return (
            // Link renders an SVG <a> here, so the broken-link checker sees every node
            // and a click navigates client-side.
            <Link
              key={n.id}
              to={`/docs/concepts/${n.id}`}
              className={n.hub ? styles.nodeHub : styles.node}>
              <title>{`${c.name}: ${c.line}`}</title>
              <rect x={n.x} y={n.y} width={w} height={H} rx={10} />
              <text
                x={cx}
                y={n.sub ? n.y + 24 : n.y + H / 2 + 5}
                textAnchor="middle"
                className={styles.nodeName}>
                {c.name}
              </text>
              {n.sub && (
                <text x={cx} y={n.y + 42} textAnchor="middle" className={styles.nodeSub}>
                  {n.sub}
                </text>
              )}
            </Link>
          );
        })}
      </svg>
      <figcaption className={styles.mapCaption}>
        Top: the hub and what keeps it honest. Middle: how work is planned, left to right.
        Bottom: how it is done, ending with a person merging and the issue closing.
      </figcaption>
    </figure>
  );
}

export default function Home(): ReactNode {
  return (
    <Layout
      title="An AI brain for multi-repo work"
      description="A brain is one repository that holds the plan, the rules and the agents' tools for work spread across many repositories, so a person and their agents think from the same place. This one plans a multi-repo identity platform.">
      <main className={styles.page}>
        <header className={styles.hero}>
          <h1 className={styles.title}>identity-brain</h1>
          <p className={styles.lede}>
            A brain is one repository that holds the plan, the rules and the agents' tools for
            work spread across many repositories, so a person and their agents think from the
            same place.
          </p>
          <p className={styles.sub}>This one plans a multi-repo identity platform.</p>
        </header>

        <section aria-labelledby="principles">
          <h2 id="principles" className={styles.kicker}>
            What makes it work
          </h2>
          <ul className={styles.principles}>
            {PRINCIPLES.map((p) => (
              <li key={p.to}>
                <Link to={`/docs/concepts/${p.to}`}>
                  <span className={styles.principleTitle}>{p.title}</span>
                  <span className={styles.principleBody}>{p.body}</span>
                </Link>
              </li>
            ))}
          </ul>
        </section>

        <section aria-labelledby="map">
          <h2 id="map" className={styles.kicker}>
            The brain as a system
          </h2>
          <ConceptMap />
          <h3 className={styles.listTitle}>The same map as a list, in reading order</h3>
          <ol className={styles.conceptList}>
            {CONCEPTS.map((c) => (
              <li key={c.id}>
                <Link to={`/docs/concepts/${c.id}`}>{c.name}</Link>
                <span> — {c.line}</span>
              </li>
            ))}
          </ol>
        </section>

        <section aria-labelledby="doors">
          <h2 id="doors" className={styles.kicker}>
            Go further
          </h2>
          <div className={styles.doors}>
            <div className={styles.door}>
              <h3>See it planning a real program</h3>
              <p>Four independent tracks behind an open-source identity library.</p>
              <Link to="/docs/roadmap">Program map →</Link>
            </div>
            <div className={styles.door}>
              <h3>Build your own brain</h3>
              <p>The ideas, one short page each, starting with the hub.</p>
              <Link to="/docs/concepts/">Concepts →</Link>
            </div>
          </div>
        </section>

        <footer className={styles.foot}>
          <span>
            Agents: start at{' '}
            <Link href="https://github.com/jamescrowley321/identity-brain/blob/main/AGENTS.md">
              AGENTS.md
            </Link>{' '}
            · <Link href="https://jamescrowley321.github.io/identity-brain/llms.txt">llms.txt</Link>
          </span>
          <Link to="/desk">Planning desk →</Link>
        </footer>
      </main>
    </Layout>
  );
}
