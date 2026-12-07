#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Persistent task list for the resume-brain skill (SQLite), and the local app that shows it.

DB: ~/.local/share/resume-work/tasks.db (override with RESUME_WORK_DB).

Commands
  last                      Print the previous run's items and actions (context for a new run).
  record <items.json>       Store a run. Prints what changed since the previous run.
  ticks                     Print the keys James ticked done in the latest run's page.
  render <out.html>         Write a static snapshot of the latest run (no ticking).
  serve [--port N]          Run the app in the foreground on http://127.0.0.1:N (default 8765).
  open [--port N]           Start the app in the background if it is not running; print its URL.
  stop [--port N]           Stop a background app started by `open`.

The app is a page plus a tiny JSON API, bound to 127.0.0.1 only. Every page load renders the
latest recorded run, so a long-running app always shows the newest list. Ticks are stored in
the same DB (table `run_ticks`), per run: a tick marks an item done in the run it was shown in,
so an item that comes back in a later run starts unticked. A page left open on an older run
is refused (409) rather than ticking into the new one.

items.json:
{
  "summary": "one-line state of the world",
  "live_elsewhere": "sessions/loops still running, or 'none'",
  "actions": ["housekeeping done, one line each"],
  "items": [
    {"key": "identity-stack#714",          # stable id, see KEYS
     "repo": "identity-stack", "kind": "pr|issue|worktree|branch|ci|handoff",
     "title": "Keycloak lost-connection recovery",
     "url": "https://github.com/...", "bucket": "<see BUCKETS>",
     "state": "DIRTY, WIP in fix-714-pi", "next": "commit WIP, rebase, request review",
     "owner": "agent|james|<session>",
     "prompt": "paste-ready agent prompt that does the next step (optional)"}
  ]
}
Items are shown in the order listed, within each bucket: list them in the order James should work them.

KEYS: <repo>#<n> PRs/issues · wt:<path relative to the hub root, absolute outside it>
      · br:<repo>:<branch> · ci:<repo>:<workflow> · note:<repo>:<short-slug> (no PR or issue yet)
"""

import argparse
import html
import json
import os
import re
import signal
import sqlite3
import subprocess
import sys
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

BUCKETS = [
    ("needs-james", "Needs you"),
    ("unblock", "Unblock mechanically"),
    ("real-work", "Real work pending"),
    ("ready-merge", "Ready to merge"),
    ("done-cleanup", "Done, clean up"),
    ("elsewhere", "Owned elsewhere"),
    ("orphan", "Unknown / orphan"),
]
BUCKET_KEYS = {k for k, _ in BUCKETS}
DB = Path(os.environ.get("RESUME_WORK_DB", Path.home() / ".local/share/resume-work/tasks.db"))
APP = "resume-brain"
DEFAULT_PORT = 8765
SCHEMA = """
create table if not exists runs(id integer primary key, ts text, summary text, live_elsewhere text);
create table if not exists items(run_id int, key text, repo text, kind text, title text, url text,
  bucket text, state text, next text, owner text, primary key(run_id, key));
create table if not exists actions(run_id int, seq int, text text);
create table if not exists meta(k text primary key, v text);
create table if not exists run_ticks(run_id int, id text, done int, updated_at text, primary key(run_id, id));
"""
MIGRATIONS = {"prompt": "alter table items add column prompt text default ''",
              "seq": "alter table items add column seq int default 0"}


def conn():
    DB.parent.mkdir(parents=True, exist_ok=True)
    c = sqlite3.connect(DB, timeout=10)
    c.row_factory = sqlite3.Row
    c.executescript(SCHEMA)
    have = {r["name"] for r in c.execute("pragma table_info(items)")}
    for col, sql in MIGRATIONS.items():
        if col not in have:
            c.execute(sql)
    return c


def doc_id(key):
    """Stable, URL-safe id for an item key."""
    return re.sub(r"[^A-Za-z0-9_\-.~:@+]", "~", key)[:200]


def last_two(c):
    return [r["id"] for r in c.execute("select id from runs order by id desc limit 2")]


def items_of(c, run_id):
    return {r["key"]: dict(r) for r in c.execute("select * from items where run_id=?", (run_id,))}


def diff(prev, cur):
    new = [k for k in cur if k not in prev]
    gone = [k for k in prev if k not in cur]
    moved = [k for k in cur if k in prev and prev[k]["bucket"] != cur[k]["bucket"]]
    return new, gone, moved


def cmd_last(c):
    ids = last_two(c)
    if not ids:
        print("(no previous run)")
        return
    r = c.execute("select * from runs where id=?", (ids[0],)).fetchone()
    print(f"Latest recorded run #{r['id']} at {r['ts']}: {r['summary']}")
    for b, label in BUCKETS:
        rows = sorted((i for i in items_of(c, ids[0]).values() if i["bucket"] == b), key=lambda i: i["seq"] or 0)
        if rows:
            print(f"\n[{label}]")
            for i in rows:
                print(f"  {i['key']}: {i['title']} | {i['state']} -> {i['next']}" + (" [prompt]" if i["prompt"] else ""))
    acts = [a["text"] for a in c.execute("select text from actions where run_id=? order by seq", (ids[0],))]
    if acts:
        print("\nActions taken that run:\n  " + "\n  ".join(acts))


def cmd_record(c, path):
    data = json.loads(Path(path).read_text())
    bad = [i.get("key") for i in data["items"] if i.get("bucket") not in BUCKET_KEYS or not i.get("key")]
    if bad:
        sys.exit(f"invalid bucket/key on: {bad}; buckets = {sorted(BUCKET_KEYS)}")
    keys = [i["key"] for i in data["items"]]
    if len(keys) != len(set(keys)):
        sys.exit("duplicate keys in items")
    for i in data["items"]:
        if i.get("url") and not i["url"].startswith("https://"):
            sys.exit(f"{i['key']}: url must be https")
    ts = time.strftime("%Y-%m-%d %H:%M")
    cur_id = c.execute("insert into runs(ts, summary, live_elsewhere) values(?,?,?)",
                       (ts, data.get("summary", ""), data.get("live_elsewhere", ""))).lastrowid
    for n, i in enumerate(data["items"]):
        c.execute("insert into items(run_id,key,repo,kind,title,url,bucket,state,next,owner,prompt,seq) "
                  "values(?,?,?,?,?,?,?,?,?,?,?,?)",
                  (cur_id, i["key"], i.get("repo", ""), i.get("kind", ""), i.get("title", ""), i.get("url", ""),
                   i["bucket"], i.get("state", ""), i.get("next", ""), i.get("owner", ""), i.get("prompt", ""), n))
    for n, a in enumerate(data.get("actions", [])):
        c.execute("insert into actions values(?,?,?)", (cur_id, n, a))
    c.commit()
    ids = last_two(c)
    print(f"recorded run #{cur_id}: {len(keys)} items")
    if len(ids) == 2:
        prev, cur = items_of(c, ids[1]), items_of(c, ids[0])
        new, gone, moved = diff(prev, cur)
        print(f"since run #{ids[1]}: {len(new)} new, {len(gone)} resolved, {len(moved)} changed bucket")
        for k in moved:
            print(f"  {k}: {prev[k]['bucket']} -> {cur[k]['bucket']}")


def ticks_of(c):
    """Ticks on the latest run, by item doc id."""
    ids = last_two(c)
    if not ids:
        return {}
    return {r["id"]: {"done": bool(r["done"]), "updatedAt": r["updated_at"]}
            for r in c.execute("select * from run_ticks where run_id=?", (ids[0],))}


def cmd_ticks(c):
    """Keys James ticked done on the latest run's page, newest first.

    Keys come from the recorded items, never from what the browser sent, so nothing but a key
    this skill wrote can reach the agent through this command.
    """
    ids = last_two(c)
    by_doc = {doc_id(k): k for k in items_of(c, ids[0])} if ids else {}
    for i, t in sorted(ticks_of(c).items(), key=lambda kv: kv[1]["updatedAt"] or "", reverse=True):
        if t["done"] and i in by_doc:
            print(by_doc[i], t["updatedAt"] or "")


def e(s):
    return html.escape(s or "")


def render_page(c, live=True):
    ids = last_two(c)
    if not ids:
        return EMPTY
    run = c.execute("select * from runs where id=?", (ids[0],)).fetchone()
    cur = items_of(c, ids[0])
    prev = items_of(c, ids[1]) if len(ids) == 2 else {}
    new, gone, moved = diff(prev, cur) if prev else ([], [], [])
    acts = [a["text"] for a in c.execute("select text from actions where run_id=? order by seq", (ids[0],))]
    counts = {b: sum(1 for i in cur.values() if i["bucket"] == b) for b, _ in BUCKETS}

    def row(i):
        badge = ""
        if i["key"] in new:
            badge = '<span class="tag new">new</span>'
        elif i["key"] in moved:
            badge = f'<span class="tag moved">was {e(dict(BUCKETS).get(prev[i["key"]]["bucket"], ""))}</span>'
        name = f'<a href="{e(i["url"])}">{e(i["key"])}</a>' if i["url"] else f"<code>{e(i['key'])}</code>"
        did = e(doc_id(i["key"]))
        prompt = (f'<details><summary>Prompt <button class="copy" type="button">Copy</button></summary>'
                  f'<pre>{e(i["prompt"])}</pre></details>') if i["prompt"] else ""
        return (f'<li data-repo="{e(i["repo"])}" data-id="{did}" data-key="{e(i["key"])}">'
                f'<input type="checkbox" class="chk" id="c-{did}" aria-label="Mark done: {e(i["title"])}">'
                f'<div class="body"><div class="top">{name} {badge}<span class="repo">{e(i["kind"])}</span></div>'
                f'<label class="t" for="c-{did}">{e(i["title"])}</label><div class="s"><b>State</b> {e(i["state"])}</div>'
                f'<div class="s"><b>Next</b> {e(i["next"])}</div>{prompt}</div></li>')

    sections = ""
    for b, label in BUCKETS:
        rows = sorted((i for i in cur.values() if i["bucket"] == b), key=lambda i: i["seq"] or 0)
        if rows:
            sections += (f'<section class="b-{b}"><h2>{label} <span class="n">{len(rows)}</span></h2>'
                         f'<ul>{"".join(row(i) for i in rows)}</ul></section>')
    resolved = "".join(f"<li><code>{e(k)}</code> {e(prev[k]['title'])}</li>" for k in gone)
    repos = sorted({i["repo"] for i in cur.values() if i["repo"]})
    chips = "".join(f'<button type="button" class="chip" data-r="{e(r)}">{e(r)}</button>' for r in repos)
    stats = "".join(f'<div class="stat b-{b}"><b>{counts[b]}</b><span>{label}</span></div>'
                    for b, label in BUCKETS if counts[b])
    return TEMPLATE.format(
        ts=e(run["ts"]), run=run["id"], summary=e(run["summary"]), live=e(run["live_elsewhere"]),
        stats=stats, sections=sections, chips=chips,
        actions="".join(f"<li>{e(a)}</li>" for a in acts) or "<li>None this run.</li>",
        resolved=f'<section><h2>Resolved since last run <span class="n">{len(gone)}</span></h2><ul class="plain">{resolved}</ul></section>' if gone else "",
        delta=f"{len(new)} new · {len(gone)} resolved · {len(moved)} moved since run #{ids[1]}" if prev else "First recorded run",
        initial=json.dumps(ticks_of(c)).replace("<", "\\u003c"), live_flag="true" if live else "false",
    )


def cmd_render(c, out):
    if not last_two(c):
        sys.exit("no runs recorded")
    Path(out).write_text(render_page(c, live=False))
    print(out)


# ---------------------------------------------------------------- local app


def make_handler(port):
    allowed_hosts = {f"127.0.0.1:{port}", f"localhost:{port}"}

    class Handler(BaseHTTPRequestHandler):
        server_version = APP

        def log_message(self, *a):  # quiet
            pass

        def send(self, code, body, ctype="application/json"):
            data = body.encode() if isinstance(body, str) else body
            self.send_response(code)
            self.send_header("Content-Type", f"{ctype}; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            self.send_header("Referrer-Policy", "no-referrer")
            self.end_headers()
            self.wfile.write(data)

        def guarded(self):
            # Refuse other Host names (DNS rebinding) and cross-site writes.
            if self.headers.get("Host") not in allowed_hosts:
                self.send(403, '{"error":"host"}')
                return False
            origin = self.headers.get("Origin")
            if self.command != "GET" and origin and origin.removeprefix("http://") not in allowed_hosts:
                self.send(403, '{"error":"origin"}')
                return False
            return True

        def do_GET(self):
            if not self.guarded():
                return
            if self.path in ("/", "/index.html"):
                with conn() as c:
                    self.send(200, render_page(c), "text/html")
            elif self.path == "/api/ticks":
                with conn() as c:
                    self.send(200, json.dumps(ticks_of(c)))
            elif self.path == "/api/health":
                with conn() as c:
                    ids = last_two(c)
                self.send(200, json.dumps({"app": APP, "run": ids[0] if ids else None, "pid": os.getpid()}))
            else:
                self.send(404, '{"error":"not found"}')

        def do_PUT(self):
            if not self.guarded():
                return
            m = re.fullmatch(r"/api/ticks/([A-Za-z0-9_\-.~:@+]{1,200})", self.path)
            if not m or not self.headers.get("Content-Type", "").startswith("application/json"):
                self.send(400, '{"error":"bad request"}')
                return
            try:
                body = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 4096)))
                done, run = bool(body["done"]), int(body["run"])
            except (ValueError, KeyError, TypeError):
                self.send(400, '{"error":"bad json"}')
                return
            ts = time.strftime("%Y-%m-%dT%H:%M:%S")
            with conn() as c:
                ids = last_two(c)
                if not ids or run != ids[0]:
                    self.send(409, '{"error":"page is for an older run; reload"}')
                    return
                if m.group(1) not in {doc_id(k) for k in items_of(c, run)}:
                    self.send(404, '{"error":"no such item in this run"}')
                    return
                c.execute("insert or replace into run_ticks values(?,?,?,?)", (run, m.group(1), int(done), ts))
            self.send(200, json.dumps({"done": done, "updatedAt": ts}))

    return Handler


def health(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/api/health", timeout=1) as r:
            data = json.loads(r.read())
        return data if data.get("app") == APP else {"foreign": True}
    except (OSError, ValueError):
        return None


def cmd_serve(port):
    conn().close()
    srv = ThreadingHTTPServer(("127.0.0.1", port), make_handler(port))
    print(f"http://127.0.0.1:{port}/", flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


def cmd_open(port):
    h = health(port)
    if h and h.get("foreign"):
        sys.exit(f"port {port} is in use by something else; pass --port")
    if not h:
        log = DB.parent / "app.log"
        DB.parent.mkdir(parents=True, exist_ok=True)
        with log.open("ab") as f:
            subprocess.Popen([sys.executable, str(Path(__file__).resolve()), "serve", "--port", str(port)],
                             stdout=f, stderr=f, stdin=subprocess.DEVNULL, start_new_session=True)
        for _ in range(50):
            time.sleep(0.1)
            if health(port):
                break
        else:
            sys.exit(f"app did not start; see {log}")
    print(f"http://127.0.0.1:{port}/")


def cmd_stop(port):
    h = health(port)
    if not h or h.get("foreign"):
        print("not running")
        return
    os.kill(h["pid"], signal.SIGTERM)
    print(f"stopped pid {h['pid']}")


EMPTY = """<!DOCTYPE html><html lang="en"><meta charset="utf-8"><title>Identity Brain Task List</title>
<p style="font:16px system-ui;margin:3rem auto;max-width:40ch">No run recorded yet. Run the resume-brain skill.</p></html>"""

TEMPLATE = r"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Identity Brain Task List</title>
<link rel="icon" href="data:,">
<style>
/* layout: header + bucket counts, repo filter, then one column of bucket sections (needs-you first) */
:root{{--bg:#f5f6f8;--fg:#1b2230;--muted:#5c6779;--line:#d8dde5;--card:#fff;--accent:#2f5bd3;
--needs:#b4471a;--unblock:#2f5bd3;--work:#6a3fb8;--ready:#1f7a4d;--done:#6b7584;--else:#8a6d1f;--orphan:#9a3b5a;
--sans:"IBM Plex Sans",system-ui,sans-serif;--mono:"IBM Plex Mono",ui-monospace,monospace}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#11151c;--fg:#e3e7ee;--muted:#97a2b4;--line:#28303c;--card:#181d26;--accent:#86a2ff;
--needs:#ff9b6b;--unblock:#86a2ff;--work:#b996ff;--ready:#6fd39f;--done:#9aa4b3;--else:#e2c46a;--orphan:#f08bab;color-scheme:dark}}}}
:root[data-theme="dark"]{{--bg:#11151c;--fg:#e3e7ee;--muted:#97a2b4;--line:#28303c;--card:#181d26;--accent:#86a2ff;
--needs:#ff9b6b;--unblock:#86a2ff;--work:#b996ff;--ready:#6fd39f;--done:#9aa4b3;--else:#e2c46a;--orphan:#f08bab;color-scheme:dark}}
body{{background:var(--bg);color:var(--fg);font:15px/1.5 var(--sans)}}
main{{max-width:980px;margin:0 auto;padding-block:28px 64px;padding-left:max(16px,env(safe-area-inset-left,0px));padding-right:max(16px,env(safe-area-inset-right,0px));display:grid;gap:24px}}
h1{{font-size:1.5rem;margin:0;text-wrap:balance}} h2{{font-size:1rem;margin:0 0 10px;display:flex;gap:8px;align-items:center}}
.meta{{color:var(--muted);margin:4px 0 0;font-size:.9rem}} .summary{{margin:8px 0 0;max-width:70ch}}
.stats{{display:flex;flex-wrap:wrap;gap:8px}}
.stat{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--c);border-radius:6px;padding:8px 12px;min-width:120px}}
.stat b{{display:block;font:500 1.3rem var(--mono);font-variant-numeric:tabular-nums}} .stat span{{color:var(--muted);font-size:.8rem}}
.b-needs-james{{--c:var(--needs)}} .b-unblock{{--c:var(--unblock)}} .b-real-work{{--c:var(--work)}} .b-ready-merge{{--c:var(--ready)}}
.b-done-cleanup{{--c:var(--done)}} .b-elsewhere{{--c:var(--else)}} .b-orphan{{--c:var(--orphan)}}
.filters{{display:flex;flex-wrap:wrap;gap:6px}}
.chip{{font:500 .8rem var(--mono);border:1px solid var(--line);background:var(--card);color:var(--fg);border-radius:99px;padding:4px 10px;cursor:pointer}}
.chip[aria-pressed="true"]{{background:var(--accent);border-color:var(--accent);color:var(--bg)}}
.chip:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
section ul{{list-style:none;margin:0;padding:0;display:grid;gap:8px}}
section li{{background:var(--card);border:1px solid var(--line);border-left:4px solid var(--c,var(--line));border-radius:6px;padding:10px 14px;min-width:0}}
.top{{display:flex;flex-wrap:wrap;gap:8px;align-items:baseline}} .top a,.top code{{font:500 .9rem var(--mono);color:var(--accent);text-decoration:none}}
.top a:hover{{text-decoration:underline}} .repo{{margin-left:auto;color:var(--muted);font:.75rem var(--mono);text-transform:uppercase;letter-spacing:.05em}}
.t{{font-weight:600;margin:2px 0 4px}} .s{{color:var(--muted);font-size:.88rem;overflow-wrap:anywhere}} .s b{{color:var(--fg);font-weight:600;margin-right:4px}}
.n{{font:500 .75rem var(--mono);background:var(--line);border-radius:99px;padding:1px 8px}}
.tag{{font:500 .7rem var(--mono);border-radius:4px;padding:1px 6px;border:1px solid currentColor}} .tag.new{{color:var(--ready)}} .tag.moved{{color:var(--needs)}}
ul.plain{{display:block;padding-left:18px;list-style:disc}} ul.plain li{{background:none;border:0;padding:2px 0}}
.panel{{background:var(--card);border:1px solid var(--line);border-radius:6px;padding:12px 16px}} .panel ul{{margin:0;padding-left:18px}}
li[hidden]{{display:none!important}}
section li[data-id]{{display:grid;grid-template-columns:auto 1fr;gap:0 12px}} .body{{min-width:0}}
.chk{{width:20px;height:20px;margin-top:2px;accent-color:var(--accent);cursor:pointer}}
.chk:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
label.t{{display:block;cursor:pointer}}
li.done{{opacity:.55}} li.done label.t{{text-decoration:line-through;text-decoration-thickness:1px}}
body.hide-done li.done{{display:none}}
details{{margin-top:6px}} summary{{cursor:pointer;font-size:.85rem;color:var(--accent);font-weight:600;display:flex;gap:10px;align-items:center;list-style:none}}
summary::-webkit-details-marker{{display:none}} summary::before{{content:"\25B8";transition:transform .15s}} details[open]>summary::before{{transform:rotate(90deg)}}
pre{{margin:8px 0 0;background:var(--bg);border:1px solid var(--line);border-radius:4px;padding:10px 12px;font:.8rem/1.55 var(--mono);white-space:pre-wrap;overflow-wrap:anywhere}}
.copy,.btn{{font:600 .78rem var(--sans);padding:3px 10px;border-radius:4px;border:1px solid var(--accent);background:var(--accent);color:var(--bg);cursor:pointer}}
.btn.ghost{{background:transparent;color:var(--accent)}} .copy.copied{{background:transparent;color:var(--accent)}}
.copy:focus-visible,.btn:focus-visible{{outline:2px solid var(--fg);outline-offset:2px}}
.bar{{display:flex;flex-wrap:wrap;gap:10px;align-items:center}} .meter{{flex:1 1 180px;height:6px;border-radius:3px;background:var(--line);overflow:hidden}}
.meter i{{display:block;height:100%;width:0;background:var(--accent);transition:width .3s}}
.count,.sync{{font:.8rem var(--mono);color:var(--muted);font-variant-numeric:tabular-nums}}
li.flash{{outline:2px solid var(--accent)}}
@media (prefers-reduced-motion:reduce){{*{{transition:none!important}}}}
</style>
</head>
<body>
<main>
<header>
<h1>Identity brain task list</h1>
<p class="meta">Run #{run} · {ts} · {delta}</p>
<p class="summary">{summary}</p>
<p class="meta"><b>Live elsewhere:</b> {live}</p>
</header>
<div class="bar"><button type="button" class="btn" id="next">Copy next prompt</button><button type="button" class="btn ghost" id="hide" aria-pressed="false">Hide done</button>
<div class="meter"><i id="meter"></i></div><span class="count" id="count"></span><span class="sync" id="sync" role="status"></span></div>
<div class="stats">{stats}</div>
<div class="filters" role="group" aria-label="Filter by repo"><button type="button" class="chip" data-r="" aria-pressed="true">all repos</button>{chips}</div>
{sections}
{resolved}
<section><h2>Housekeeping done this run</h2><div class="panel"><ul>{actions}</ul></div></section>
</main>
<script>
var LIVE={live_flag}, RUN={run}, state={initial};
var $=function(s,el){{return (el||document).querySelector(s)}}, $$=function(s){{return Array.prototype.slice.call(document.querySelectorAll(s))}};
var writing={{}};
var rows=$$('section li[data-id]');
$$('.chip').forEach(function(b){{b.addEventListener('click',function(){{
  var r=b.dataset.r;$$('.chip').forEach(function(x){{x.setAttribute('aria-pressed',x===b?'true':'false')}});
  rows.forEach(function(li){{li.hidden=!!r&&li.dataset.repo!==r}});
}})}});
function paint(){{
  var done=0;rows.forEach(function(li){{var d=!!(state[li.dataset.id]&&state[li.dataset.id].done);li.classList.toggle('done',d);$('.chk',li).checked=d;if(d)done++}});
  $('#count').textContent=done+' / '+rows.length+' done';$('#meter').style.width=(rows.length?100*done/rows.length:0)+'%';
}}
function copy(text,btn,pre,det,label){{
  var ok=function(){{btn.textContent='Copied';btn.classList.add('copied');setTimeout(function(){{btn.textContent=label;btn.classList.remove('copied')}},1600)}};
  var fallback=function(){{if(det)det.open=true;var r=document.createRange();r.selectNodeContents(pre);var s=getSelection();s.removeAllRanges();s.addRange(r);btn.textContent='Press Ctrl+C'}};
  try{{navigator.clipboard.writeText(text).then(ok,fallback)}}catch(e){{fallback()}}
}}
rows.forEach(function(li){{
  $('.chk',li).addEventListener('change',function(e){{toggle(li,e.target.checked)}});
  var b=$('.copy',li);if(b)b.addEventListener('click',function(e){{e.preventDefault();e.stopPropagation();copy($('pre',li).textContent,b,$('pre',li),$('details',li),'Copy')}});
}});
$('#next').addEventListener('click',function(){{
  var li=rows.find(function(x){{return !x.hidden&&!x.classList.contains('done')&&$('pre',x)}});
  if(!li){{this.textContent='No prompts left';return}}
  $$('li.flash').forEach(function(x){{x.classList.remove('flash')}});li.classList.add('flash');li.scrollIntoView({{block:'center'}});
  copy($('pre',li).textContent,this,$('pre',li),$('details',li),'Copy next prompt');
}});
$('#hide').addEventListener('click',function(){{var on=document.body.classList.toggle('hide-done');this.setAttribute('aria-pressed',on?'true':'false')}});
function toggle(li,done){{
  var id=li.dataset.id;state[id]=Object.assign({{}},state[id]||{{}},{{done:done}});paint();
  if(!LIVE){{$('#sync').textContent='Snapshot: ticks are not saved';return}}
  $('#sync').textContent='Saving…';
  writing[id]=(writing[id]||Promise.resolve()).then(function(){{
    return fetch('/api/ticks/'+encodeURIComponent(id),{{method:'PUT',headers:{{'Content-Type':'application/json'}},body:JSON.stringify({{done:done,run:RUN}})}});
  }}).then(function(r){{if(!r.ok)throw r.status;$('#sync').textContent='Saved'}}).catch(function(e){{$('#sync').textContent=e===409?'Not saved: a newer run exists, reload':'Not saved ('+e+')'}});
}}
paint();
$('#sync').textContent=LIVE?'Saved locally':'Snapshot: ticks are not saved';
</script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd")
    sub.add_parser("last")
    sub.add_parser("record").add_argument("file")
    sub.add_parser("ticks")
    sub.add_parser("render").add_argument("out")
    for name in ("serve", "open", "stop"):
        sub.add_parser(name).add_argument("--port", type=int, default=int(os.environ.get("RESUME_WORK_PORT", DEFAULT_PORT)))
    a = ap.parse_args()
    cmd = a.cmd or "last"
    if cmd in ("last", "ticks") and not DB.exists():
        print("(no previous run)" if cmd == "last" else "")  # read-only: don't create the DB
        return
    if cmd == "serve":
        return cmd_serve(a.port)
    if cmd == "open":
        return cmd_open(a.port)
    if cmd == "stop":
        return cmd_stop(a.port)
    with conn() as c:
        {"last": lambda: cmd_last(c), "record": lambda: cmd_record(c, a.file),
         "ticks": lambda: cmd_ticks(c), "render": lambda: cmd_render(c, a.out)}[cmd]()


if __name__ == "__main__":
    main()
