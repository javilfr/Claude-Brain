# Research kit: claim checker

`python3 kits/research/claimcheck.py <memo-or-evidence.md> [--cache DIR] [--offline]`

Checks every claim id in a research memo or evidence log against the page it cites.

## Line format

One claim per line (a markdown table row works too):

    C1 | https://example.org/page | "exact sentence copied from the page" | claim as written in the memo (optional)

- Id `C<number>`, then the URL, then the quote in straight or curly double quotes.
- Numbers checked are those in the claim text (last field), or in the quote when there is no claim text.

## Verdicts per claim

| Verdict | Meaning | Fails? |
|---|---|---|
| OK | reachable, quote present (case, whitespace, punctuation ignored), every number on the page | no |
| UNCHECKED | PDF, not parsed | no (flag) |
| WALL | HTTP 401/403/429 or a captcha/bot page | no (flag) |
| FAIL | unreachable, quote absent, or a number absent | yes |

Last line `PASS n/n` or `FAIL k/n <ids>`; exit 0 or 1. Each URL is fetched once and cached
(default `~/.cache/claimcheck`); `--offline` uses only the cache. Tests: `tests/test_research_check.py`.
