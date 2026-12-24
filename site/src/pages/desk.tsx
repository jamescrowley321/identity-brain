import type {ReactNode} from 'react';
import Link from '@docusaurus/Link';
import Layout from '@theme/Layout';
import styles from './desk.module.css';

/**
 * The planning desk: James's working links. Links only, by design: it never shows a
 * count or a status, because a static page that claimed to know either would recreate
 * the retired markdown tracker. The live state is behind each link.
 */

const GH = 'https://github.com/jamescrowley321';
const OWNER = 'jamescrowley321';

/**
 * A GitHub search across several repositories. github.com/search works signed out; the
 * /issues and /pulls dashboards send signed-out visitors to the login page.
 */
const search = (kind: 'issues' | 'pullrequests', type: 'issue' | 'pr', repos: string[], extra = '') =>
  `https://github.com/search?type=${kind}&q=${encodeURIComponent(
    [`is:open`, `is:${type}`, ...repos.map((r) => `repo:${OWNER}/${r}`), extra]
      .filter(Boolean)
      .join(' '),
  )}`;

type DeskLink = {label: string; href?: string; to?: string; marker: string; note?: string};
type Track = {name: string; repos: string; links: DeskLink[]};

const TRACKS: Track[] = [
  {
    name: 'Library',
    repos: 'identity-model',
    links: [
      {label: 'Plan: program map, track 1', to: '/docs/roadmap#track-1--identity-model-the-library', marker: 'site'},
      {label: 'Open issues in identity-model', href: `${GH}/identity-model/issues`, marker: 'external'},
    ],
  },
  {
    name: 'Proving ground',
    repos: 'identity-stack',
    links: [
      {label: 'Plan: program map, track 2', to: '/docs/roadmap#track-2--identity-stack-proving-ground-and-sandbox', marker: 'site'},
      {label: 'Open issues in identity-stack', href: `${GH}/identity-stack/issues`, marker: 'external'},
    ],
  },
  {
    name: 'Expertise',
    repos: 'oss-admin, terraform-provider-descope (retiring)',
    links: [
      {label: 'Plan: program map, track 3', to: '/docs/roadmap#track-3--expertise-terraform-provider-descope-oss-admin', marker: 'site'},
      {
        label: 'Open issues in terraform-provider-descope',
        href: `${GH}/terraform-provider-descope/issues`,
        marker: 'external',
        note: 'The fork is being retired in favour of the official descope/descope provider; its open items are moot.',
      },
      {
        label: 'Open issues in oss-admin',
        href: `${GH}/oss-admin/issues`,
        marker: 'needs access',
        note: 'oss-admin is private; the link only opens for accounts that can see it.',
      },
    ],
  },
  {
    name: 'Governed brain',
    repos: 'identity-brain (research only)',
    links: [
      {label: 'Plan: program map, track 4', to: '/docs/roadmap#track-4--governed-brain-research-gated', marker: 'site'},
      {label: 'Where it stands', to: '/docs/governed-brain-where-it-stands', marker: 'site'},
      {
        label: 'Issues in identity-brain mentioning the governed brain',
        href: search('issues', 'issue', ['identity-brain'], '"governed brain"'),
        marker: 'external',
        note: 'The program map says when issues are filed for this track.',
      },
    ],
  },
];

const ACROSS: DeskLink[] = [
  {
    label: 'Open pull requests: identity-model, identity-stack, terraform-provider-descope, identity-brain',
    href: search('pullrequests', 'pr', ['identity-model', 'identity-stack', 'terraform-provider-descope', 'identity-brain']),
    marker: 'external',
  },
  {
    label: 'Open pull requests in oss-admin',
    href: `${GH}/oss-admin/pulls`,
    marker: 'needs access',
    note: 'Private repository; read-only to agents.',
  },
  {label: 'Open issues in identity-brain (the hub itself)', href: `${GH}/identity-brain/issues`, marker: 'external'},
  {
    label: 'status.md: which issues belong to which epic or loop',
    href: `${GH}/identity-brain/blob/main/_bmad-output/implementation-artifacts/status.md`,
    marker: 'external',
  },
  {
    label: 'Ralph runner guide: the loop prompts and how to launch one',
    href: `${GH}/identity-brain/blob/main/_bmad-output/implementation-artifacts/ralph-runner-guide.md`,
    marker: 'external',
  },
  {
    label: 'Task list from the last resume-brain run',
    href: 'http://127.0.0.1:8765/',
    marker: 'local only',
    note: 'Served on this machine by the resume-brain skill (taskdb.py open). It does not load anywhere else.',
  },
];

function Row({l}: {l: DeskLink}): ReactNode {
  return (
    <li className={styles.row}>
      {l.to ? <Link to={l.to}>{l.label}</Link> : <Link href={l.href}>{l.label}</Link>}
      <span className={styles.marker} data-marker={l.marker}>
        {l.marker}
      </span>
      {l.note && <span className={styles.note}>{l.note}</span>}
    </li>
  );
}

export default function Desk(): ReactNode {
  return (
    <Layout
      title="Planning desk"
      description="Working links for the identity-brain program: each track's plan and issue search, open pull requests across the repositories, the artifact-to-issue map and the local task list. Links only; no status.">
      <main className={styles.page}>
        <h1>Planning desk</h1>
        <p className={styles.lede}>
          My working links. This page never shows counts or status: the plan is on this site,
          and what is open or done is behind each link, in the system that holds it.
        </p>

        <h2>By track</h2>
        <div className={styles.tracks}>
          {TRACKS.map((t) => (
            <section key={t.name} className={styles.track}>
              <h3>{t.name}</h3>
              <p className={styles.repos}>{t.repos}</p>
              <ul className={styles.links}>
                {t.links.map((l) => (
                  <Row key={l.label} l={l} />
                ))}
              </ul>
            </section>
          ))}
        </div>

        <h2>Across the repositories</h2>
        <ul className={styles.links}>
          {ACROSS.map((l) => (
            <Row key={l.label} l={l} />
          ))}
        </ul>

        <p className={styles.foot}>
          Why links and not numbers: <Link to="/docs/concepts/plan-not-status">Plan, not status</Link>.
          Which repository belongs to which track: the <Link to="/docs/roadmap">program map</Link>.
        </p>
      </main>
    </Layout>
  );
}
