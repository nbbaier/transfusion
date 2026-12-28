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

## Existing issues and blockers

- Link an existing child with `gh issue edit <parent> --add-sub-issue <child>`.
- Add a blocker with `gh issue edit <child> --add-blocked-by <blocker>`.
- Count open blockers with
  `gh api repos/{owner}/{repo}/issues/<n> --jq .issue_dependencies_summary.blocked_by`.
  The `blockedBy` field of `gh issue view` also includes closed blockers.

## Wayfinding operations

`/wayfinder` keeps its map in one issue, with tickets as sub-issues.

- **Map**: label the issue `wayfinder:map`.
- **Ticket**: create it with `--parent <map>` and label it `wayfinder:research`,
  `wayfinder:prototype`, `wayfinder:grilling`, or `wayfinder:task`.
- **Frontier**: take the first open, unassigned, unblocked ticket in map order:

  ```sh
  gh api --paginate repos/{owner}/{repo}/issues/<map>/sub_issues --jq '.[] | select(.state == "open" and (.assignees | length) == 0 and .issue_dependencies_summary.blocked_by == 0) | "#\(.number) \(.title)"'
  ```

- **Claim**: run `gh issue edit <n> --add-assignee @me` before any other work.
- **Resolve**: comment with the answer, close the ticket, then add a summary
  and link under the map's `## Decisions so far` heading.
