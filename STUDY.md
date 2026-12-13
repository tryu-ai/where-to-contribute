# What happened to the share of merged PRs?

[Plan](protocol.md) · [Selection](repositories.json) · [Aggregate inputs](cohorts.json) · [All summaries](summary.json) · [Policy sources](guidance.json)

## Design and main result

The list and analysis plan were hashed locally before collecting these target cohorts. There was no external registration or independent timestamp. Current contribution notes, the count-vs-share comparison and threshold sweeps were added after collection. Primary merge window and thresholds follow the plan.

The search covered visible public PRs opened during 13 Oct–9 Nov 2025 UTC (5,575) and 12 Oct–8 Nov 2026 UTC (21,624), Monday through Sunday inclusive for four weeks each. For every PR the merge outcome has a full 28-day observation period. A PR merged later than 28 days counts the same as an unmerged PR in this measure. The comparison does not estimate time to eventual acceptance.

The main selection excludes drafts at lookup. It requires a User author and a GitHub relationship value of CONTRIBUTOR, FIRST_TIMER, FIRST_TIME_CONTRIBUTOR or NONE. It excludes OWNER, MEMBER and COLLABORATOR. A repository affiliation, draft state or label observed in December might not match what it was in October. Active contributors newly added to a team can change the composition of earlier cohorts. Hidden memberships, deleted records, private mirrors, imported code and automation on User accounts complicate interpretation. We have no author identifiers for resolving these cases.

| View | Earlier merged / eligible | Later merged / eligible |
|---|---:|---:|
| All 60, pooled | 1,724 / 2,913 (59.18%) | 4,412 / 10,634 (41.49%) |
| Same 22 projects with at least 20 per window, pooled | 1,354 / 2,256 (60.02%) | 4,052 / 9,619 (42.13%) |
| All 60, merge or formal review in 7 days | 1,626 / 2,913 | 3,965 / 10,634 |

The primary comparison gives one vote per qualifying repository, taking the median of the individual percentage-point changes. Among 22, 19 shares fell and 3 rose. Submission counts rose in 20. Merge counts rose in 16, including 13 with falling shares. More eligible submissions and more timely merges can coincide with a smaller fraction merged. Counts alone cannot locate a bottleneck. Possible changes include routing rules, author mix, scope, release cycles and reviewers. This design cannot identify which mechanisms caused a change.

## Robustness and missingness

| Cohort | Repositories | Share fell | Median change in percentage points |
|---|---:|---:|---:|
| Main | 22 | 19 | −16.84 |
| Include drafts in the same relationship group | 23 | 20 | −16.94 |
| Non-draft User authors regardless of label | 27 | 22 | −13.43 |
| Main, at most five files and 100 total lines added and deleted | 15 | 13 | −18.14 |

The five largest by 2026 default volume removed gives −16.94 points. Leaving out one repository at a time yields medians between −16.94 and −16.74 points. Changing the minimum to 10, 30 or 50 per period gives 29, 17 and 10 pairs, with medians −16.49, −16.74 and −15.49 respectively. Each choice can change which projects enter. These checks describe a single purposeful sample. They do not create a random sample or correct self-selection.

Only formal User approvals and requests for changes visible at lookup count toward the seven-day review measure. Review authors need not be maintainers. No comments, issues or other interactions are counted. The first 20 qualifying-state review entries are examined. We bound possibly omitted early reviews rather than treating them as negative. The chart presents optional descriptive Wilson intervals for the main group with at least 20 observations. Repeated contributors and correlated PRs invalidate an assumption of independent draws. Do not use those intervals to rank projects.

The 76 linked files provide evidence for selective guidance as of 13 Dec 2026 UTC. The project notes show a single prominent consideration per project. Other agreements, rules, review constraints and exceptions may apply. The app provides current branch links as well as pinned snapshots. The historical windows precede this policy reading. A restrictive rule could have changed during or after them.

## Recheck

[GitHub search](https://docs.github.com/en/search-github/searching-on-github/searching-issues-and-pull-requests) · [GraphQL PR fields](https://docs.github.com/en/graphql/reference/pulls) · [Rate limits](https://docs.github.com/en/graphql/overview/rate-limits-and-query-limits-for-the-graphql-api) · [Acceptable use](https://docs.github.com/en/site-policy/acceptable-use-policies/github-acceptable-use-policies)

The checks in [README](README.md) run against the frozen bins. An independent SQLite recount expands each bin into synthetic indicator rows and checks all 3,360 base counts across four samples. It verifies aggregation, not source completeness. Query timestamps, source windows and category definitions are retained for audit. No usernames, individual identifiers or PR descriptions are included.

Optional fresh collection requires an authenticated GitHub CLI, access to public GitHub.com GraphQL and enough request budget. This is a separate, read-only operation. It divides busy periods by date, verifies totals and stops on inconsistent results or quota restrictions. The collector uses PR numbers in memory for deduplication, then writes only aggregate bins. Results can drift when statuses and repository policies change. Keep new data outside the frozen application.

```sh
python3 collect.py --out .data/refresh --repo huggingface/lerobot --year 2026
python3 collect.py --out .data/refresh
python3 analyze.py --input .data/refresh --out .data/reanalysis
```

The first command checks a single window. The last requires all 120 cohorts. Reuse the data only within the applicable terms. Keep research publications open access. No profiling, unsolicited contact or automated posting.
