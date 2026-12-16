# mcp-server-review-packet

Shows: a complete AI tool security review of one public MCP server, with every claim sourced and the packet's own consistency machine-checked. Run it in 60s: `python3 evaluate.py`

<!-- if-then:begin sha=dcdd989f -->
Checks one MCP server's review packet is internally consistent, not that it is true.

| if | then | expect |
|---|---|---|
| you want to see nine planted packet faults each rejected and two clean controls pass | run `python3 evaluate.py` | exit 0, last lines below |

```text
| unmarked_basis | FAIL | FAIL | basis | yes |
| too_few_threats | FAIL | FAIL | min_threats | yes |
| bad_capability | FAIL | FAIL | manifest | yes |
| control_none_ok | PASS | PASS | - | yes |
cases: 11/11 match
```

| caught | limit |
|---|---|
| missing_tool FAIL as expected; threat_no_control FAIL as expected; uncited_url FAIL as expected; too_few_threats FAIL as expected; real PASS; control_none_ok PASS; cases: 11/11 match | The checker tests consistency, not truth. Several claims are marked ASSUMED, and the NIST mapping is judgment. Held-out score is 13/17, with 7/11 defective packets caught. |

Exit 0 means these checks passed on this repo's own cases. It does not grade any other result.
<!-- if-then:end -->

Where this fits: NIST AI RMF function MAP. Sources in SOURCES.md.

## The problem

An agent that connects to an MCP server inherits whatever that server can do. A security review of the server usually exists as a document nobody can check. Tools are missing from the permissions list. A threat has no stated control. A recommendation maps to no requirement. A source is cited that was never recorded. The reader has to trust the reviewer.

This packet reviews one real server, the reference filesystem server in the public modelcontextprotocol/servers repository, package version 2.0.1. Every statement about the server is marked as read from a cited source or assumed. A small checker then tests the packet against itself, so a reader can run one command and see that the review is internally consistent. A sibling repository, mcp-manifest-scan, scans manifests statically; this packet is a manual review and does not reuse its code.

## Quickstart

```sh
make test
```

`make selftest` runs the planted-bug check: each planted bug must make the tests fail.

## Run it (60s)

```
python3 evaluate.py
```

It runs the checker over the real packet and over every planted case, prints a table, writes PROOF.json, and ends with a line like `cases: 11/11 match`. It exits 1 if any case does not match its expected result.

For the full proof, with tests and mutants:

```
python3 -m pip install --require-hashes -r requirements-dev.txt
bash run.sh
```

`run.sh` honors `PY`, for example `PY=python3.12 bash run.sh`. It exits 0 only if evaluate, pytest and mutants all pass. The last line of the mutants run is `mutants: caught 9/9`.

Standard library Python only. No network at run time. The server is never started or contacted.

## What is in the packet

- manifest/filesystem-server.json: the tool inventory, with parameters, capability class, source URL and confidence per tool.
- review/PERMISSIONS-INVENTORY.md: per tool, what it can touch, the blast radius under prompt injection, and the mitigations read from the source.
- review/THREAT-MODEL.md: 14 threats in STRIDE form, with likelihood, impact, existing control, residual risk and a recommendation, and a list of ten recommendations.
- review/NIST-800-171-MAP.md: each recommendation mapped to NIST SP 800-171 Rev 2 requirement IDs, with uncertain ones marked VERIFY.
- review/VERDICT.md: the verdict, the conditions, the residual risk accepted and the exact scope.
- SOURCES-CITED.md: every URL the packet cites, with what was read from it.

## How it works

`checker.py` loads the six files above and applies nine rules. Each returns a list of problems, and a rule that crashes counts as a failure.

| Rule | Checks |
|---|---|
| manifest | every tool has a capability in read, write, list, move or search, a parameter list, a source URL and a confidence level |
| tools | every manifest tool has a heading in the permissions inventory |
| min_threats | at least 10 threats |
| controls | every threat has an existing control or the word NONE |
| basis | every threat basis starts with READ-FROM-SOURCE (and carries a URL) or ASSUMED |
| rec_nist | every recommendation, and every recommendation a threat refers to, has a NIST row |
| nist_ids | every requirement ID matches `3.[0-9]+.[0-9]+`, optionally followed by VERIFY |
| urls | every URL cited anywhere appears in SOURCES-CITED.md |
| scope | the verdict states a decision and a Scope section that says static, one version and no runtime |

A missing or empty packet file exits 2, not 0. `evaluate.py` reads `cases/expected.json`, runs each case, and requires the failing rules to be exactly the expected one. `make_cases.py` builds the planted cases from the real packet and refuses to run if an edit no longer matches exactly once.

## What each planted case shows

Each case is a directory under `cases/` holding only the files it changes. The real packet and all cases are checked in one run.

- real: the packet as published passes.
- missing_tool: one tool heading is renamed in the inventory. The tools rule fails.
- threat_no_control: a threat has an empty control cell. The controls rule fails.
- rec_no_nist: a recommendation has no NIST row. The rec_nist rule fails.
- malformed_id: one requirement ID is written `3.1.x`. The nist_ids rule fails.
- uncited_url: the inventory cites a URL that is not in the sources file. The urls rule fails.
- verdict_no_scope: the Scope section is removed from the verdict. The scope rule fails.
- unmarked_basis: a READ-FROM-SOURCE claim carries no URL. The basis rule fails.
- too_few_threats: only nine threats remain. The min_threats rule fails.
- bad_capability: a tool is given the capability execute, which is not one of the five classes. The manifest rule fails.
- control_none_ok: a control cell says NONE. This must pass, which shows the controls rule rejects an empty cell and not an honest NONE.

## Mutants

`mutants.py` copies the repository to a scratch directory, inserts an early return into one rule function, and runs that copy's `evaluate.py`. An unmodified copy must pass first. Each mutant is killed only if evaluate exits 1 and names the planted case for that rule as a mismatch. There is one mutant per rule, nine in all, and the run ends with `mutants: caught 9/9`. Copies are left in the directory given by `--tmp`, default the system temp directory. Nothing is removed.

## Held-out result

Held-out: 13/17 match (7/11 defective packets caught, 6/6 sound packets passed). Reproduce with `python3 heldout.py`. The 17 cases in `heldout/` were written and labelled before the checker was run on them, then run once; nothing was changed afterwards. The four misses are a requirement ID that is well formed but in the wrong family (h06) and a scope that contradicts itself (h07). The other two are a duplicated threat ID (h09) and a removed Conditions section (h11). The checker has no rule for any of them.

## Honesty

This is a static review of one version of one server at one commit. Nothing was run: no runtime testing, and the server was never started or contacted. The pages were read from the main branch on 2026-10-24 through a page-to-text summariser, not as raw files. So most details are MED confidence and are labelled so. The latest commit touching the server's directory at that time is recorded in SOURCES-CITED.md. A page may differ from that commit if the branch moved during the read. The author is not affiliated with the project. Findings are about defaults and configuration, not disclosed vulnerabilities. Nothing here was reported as a vulnerability because nothing found is one.

## Limitations

- The checker tests consistency, not truth. It cannot tell whether a cited page says what the packet says it does.
- Several claims are ASSUMED and marked so, for example whether move_file replaces an existing destination and whether a check-to-use race exists on symlinks.
- Source details come from a summariser. Re-read the primary files at the pinned commit before relying on a row.
- The NIST mapping is judgment. Requirement titles were written from memory, the published document was not retrieved, and rows marked VERIFY are uncertain.
- The review covers the server, not the client, the host or the model. Prompt injection is treated as a model behaviour assumption, not something tested.
- One version only. A later release can change every row.
- The 17 held-out cases are synthetic and author-written, by the same author as the rules. So they are not independent of the author's view of what a defect is. The labels are the author's judgement. The count is small, and the result is a rate on these cases only.

## Hostile review

1. Is this a vulnerability report? No. It records default behaviour and configuration risk. The high residual items, such as a prompt-injected caller reading files in scope, follow from what a filesystem tool is for.
2. Why trust the citations? You should not trust them blindly. The checker shows each URL is listed in the sources file, not that the page says what is claimed. The sources file states how the pages were read.
3. Why is the verdict not stronger either way? The static evidence supports the path controls and does not support any claim about audit, confirmation or limits that was not found. Absence in a summary is weak evidence, so those rows are marked LOW or ASSUMED.
4. Are the mutants a trick? Each one disables a single rule and must let its own planted case pass. A mutant that changed nothing would survive and fail the run. Rules with no planted case would be caught by a test that pairs every rule with a case.
5. Does NIST 800-171 even apply? It applies to protecting controlled information in non-federal systems. It is used here as a familiar control vocabulary. Applying it is a decision for whoever owns that scope.

## CI

The workflow in .github/workflows/ci.yml runs `python evaluate.py`, `python -m pytest -q` and `python mutants.py` on push and pull request.

## License

MIT, see LICENSE.

Agent verification contract: [AGENTS.md](AGENTS.md)
