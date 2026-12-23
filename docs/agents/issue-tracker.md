# GitHub Issues

Use `gh` from this checkout. Before filing the first issue in a session,
verify that `gh repo view --json nameWithOwner` returns `nbbaier/transfusion`.

- Publish specs and tickets with `gh issue create`. Use `--body-file -` for multiline text.
- Fetch tickets with `gh issue view <n> --json number,title,body,labels,comments`.
- Find open work with `gh issue list --state open`. Filter with `--label`.
- Link child issues with `--parent` and dependencies with `--blocked-by`.
  A ticket is unblocked when all its blockers are closed.
- Change labels with `gh issue edit`. Post the reason with `gh issue comment`
  before closing with `gh issue close`.

**PRs as a request surface: no.**
