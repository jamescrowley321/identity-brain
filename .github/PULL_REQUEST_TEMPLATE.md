## Summary

<!-- What does this change and why? -->

Closes jamescrowley321/<repo>#N

<!--
Link the issue this pull request resolves, written out in full even for an identity-brain
issue: GitHub's closing keywords understand only `owner/repo#N` or a bare `#N`, and a bare
`#N` breaks the naming rule in AGENTS.md. Use
"Refs" instead of "Closes" when the issue should stay open. No issue? Say so here, and file
one if the work will outlive this pull request: status lives in GitHub issues.
-->

## Verification

<!--
How do you know this is true? Name what you checked it against — a file in a sibling repo,
a GitHub issue, a live API response. "Verified against another planning document" is not
verification; those are the documents under suspicion.
-->

## AI provenance

<!--
If any part of this PR was AI-assisted, check the box and fill in the harness and model.
-->
- [ ] This PR was AI-assisted
- Harness/agent:
- Model(s):

## Checklist

- [ ] `npm run build` in `site/` succeeds (fails on any broken internal link)
- [ ] No status words added to a markdown file — status lives in GitHub issues
- [ ] No invented identifier scheme; work referenced as `repo#N`
- [ ] Anything that will age is dated
- [ ] New documents have the four front-matter keys and a `site/sidebars.ts` entry
