# repos/

Child repositories, cloned here as `repos/<owner>/<repo>/`. Each is an independent git
repository with its own history, branches and pull requests. This hub ignores everything in
this folder except this file.

From the hub root. Safe to re-run: it clones what is missing, fast-forwards what is already
there, and installs each child's commit hooks (worktrees share them).

```bash
for r in identity-model identity-stack; do
  d="repos/jamescrowley321/$r"
  if [ -d "$d/.git" ]; then
    git -C "$d" pull --ff-only
  else
    git clone "git@github.com:jamescrowley321/$r.git" "$d"
  fi
  if [ -f "$d/.pre-commit-config.yaml" ]; then (cd "$d" && uvx pre-commit install); fi
done
```

`pull --ff-only` fails loudly if a child's primary clone is off its default branch or has
diverged. That is the point: branch work belongs in `worktrees/`, not in `repos/`.

`terraform-provider-descope` was archived on 2026-12-24 and is no longer cloned. If you still have
`repos/jamescrowley321/terraform-provider-descope`, remove it, or `tools/check_hub.py` fails.

`oss-admin` is left out on purpose: it is read-only to agents (see `AGENTS.md`), so clone it
by hand only when a person is working on it.

Which repositories belong here, and why, is the table under *Child repositories* in
[`AGENTS.md`](../AGENTS.md). The layout and its rules are in
[Workspace layout](../docs/workspace-layout.md).
