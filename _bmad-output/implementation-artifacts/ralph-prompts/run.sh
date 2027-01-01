#!/usr/bin/env bash
# Launch a ralph loop with zero manual setup.
#   Usage: run.sh <loop-name> [repo] [base]   (repo defaults to identity-model, base to main)
#   e.g.:  run.sh pim-consolidation
#          run.sh identity-model-stack identity-model release/v5
# Uses the hub's child clone repos/jamescrowley321/<repo>, falling back to ~/repos/auth/<repo>.
# Creates a dedicated worktree <hub>/worktrees/<repo>/ralph-<loop> off origin/<base>, drops the
# prompt in as PROMPT.md, and runs ralph. If hats/<loop>.yml exists it is loaded
# as the hat collection. Relaunching reuses an existing worktree, including a legacy
# /tmp/<loop>-ralph one. One loop per repo at a time, unless RALPH_CLONE=1: then the loop gets
# its own clone <hub>/worktrees/<repo>/<loop>-clone and its worktree is cut from that, so loops
# sharing a repo never share a git dir (e.g. cert-go + cert-rust).
#          RALPH_CLONE=1 run.sh identity-model-cert-go identity-model main
# On exit it copies .ralph/events-*.jsonl and .ralph/stack-ledger.md to <hub>/loop-logs/<repo>/<loop>/<UTC time>/.
set -euo pipefail
loop="${1:?usage: run.sh <loop-name> [repo] [base]}"
repo="${2:-identity-model}"
base="${3:-main}"
here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
prompt="${here}/${loop}.md"
hats="${here}/hats/${loop}.yml"
[[ -f "$prompt" ]] || { echo "no such prompt: $prompt" >&2; exit 1; }
# The primary hub checkout, even when this script runs from a hub worktree.
hub="$(dirname "$(git -C "$here" rev-parse --path-format=absolute --git-common-dir)")"
if [[ -d "$hub/repos/jamescrowley321/$repo/.git" ]]; then
  src="$hub/repos/jamescrowley321/$repo"
elif [[ -d ~/repos/auth/"$repo" ]]; then
  src=~/repos/auth/"$repo"
else
  echo "no checkout of $repo: run the clone loop in $hub/repos/README.md" >&2; exit 1
fi
# Never a hidden folder: some linters skip paths with a hidden component.
wt="$hub/worktrees/$repo/ralph-$loop"
[[ -d "/tmp/${loop}-ralph" ]] && wt="/tmp/${loop}-ralph"
if [[ "${RALPH_CLONE:-0}" == 1 ]]; then
  clone="$hub/worktrees/$repo/${loop}-clone"
  [[ -d "/tmp/${loop}-clone" ]] && clone="/tmp/${loop}-clone"
  [[ -d "$clone" ]] || git clone --no-checkout "$(git -C "$src" remote get-url origin)" "$clone"
  src="$clone"
fi
cd "$src"
git fetch origin
if [[ -d "$wt" ]]; then
  # Relaunch: keep the worktree and its .ralph/ state (e.g. a stack ledger).
  echo "reusing existing worktree $wt"
else
  git worktree add "$wt" -b "ralph/${loop}" "origin/${base}"
fi
cp "$prompt" "$wt/PROMPT.md"
cd "$wt"
# Keep a copy of the loop's event logs and stack ledger in <hub>/loop-logs/<repo>/<loop>/<UTC
# time>/ (git-ignored): .ralph/ goes with the worktree. ralph is exec'd so it keeps this PID and
# receives every signal directly; a watcher that ignores INT, HUP and TERM copies the files
# once that PID is gone, however the loop ended.
save_logs() {
  local f out files=()
  for f in "$wt"/.ralph/events-*.jsonl "$wt"/.ralph/stack-ledger.md; do
    [[ -f "$f" ]] && files+=("$f")
  done
  (( ${#files[@]} )) || return 0
  out="$hub/loop-logs/$repo/$loop/$(date -u +%Y-%m-%dT%H%M%SZ)"
  if mkdir -p "$out" && cp -p "${files[@]}" "$out/"; then
    echo "loop logs saved to $out" >&2
  else
    echo "run.sh: could not save loop logs to $out" >&2
  fi
}
pid=$$
( trap '' INT HUP TERM; while kill -0 "$pid" 2>/dev/null; do sleep 5; done; save_logs ) </dev/null &
if [[ -f "$hats" ]]; then
  # ralph (seen in 2.13.0) ignores the limits in a hats file and falls back to 100 iterations and
  # 4 hours, so put the hats file's event_loop into the main config, where it does apply.
  mkdir -p "$wt/.ralph"
  config="$wt/.ralph/run-config.yml"
  # Run from the launcher's folder with -I and --no-config: the worktree holds files an agent
  # wrote, and none of them may be imported or configure uv here.
  ( cd "$here" && uv run --no-project --no-config --with pyyaml python -I - "$wt/ralph.yml" "$hats" "$config" ) <<'PY'
import sys

import yaml

main, hats, out = sys.argv[1:]


def load(path):
    with open(path) as f:
        data = yaml.safe_load(f) or {}
    if not isinstance(data, dict) or not isinstance(data.get("event_loop") or {}, dict):
        sys.exit(f"run.sh: {path}: expected a mapping, with event_loop a mapping")
    return data


config = load(main)
limits = load(hats).get("event_loop") or {}
config["event_loop"] = {**(config.get("event_loop") or {}), **limits}
with open(out, "w") as f:
    yaml.safe_dump(config, f, sort_keys=False)
PY
  exec ralph run -c "$config" -H "$hats" --idle-timeout 0
fi
exec ralph run --idle-timeout 0
