# repos/

Child repositories, cloned here as `repos/<owner>/<repo>/`. Each is an independent git
repository with its own history, branches and pull requests. This hub ignores everything in
this folder except this file.

From the hub root:

```bash
for r in identity-model identity-stack terraform-provider-descope; do
  git clone "git@github.com:jamescrowley321/$r.git" "repos/jamescrowley321/$r"
done
```

`oss-admin` is left out on purpose: it is read-only to agents (see `AGENTS.md`), so clone it
by hand only when a person is working on it.

Which repositories belong here, and why, is the table under *Child repositories* in
[`AGENTS.md`](../AGENTS.md). The layout and its rules are in
[Workspace layout](../docs/workspace-layout.md).
