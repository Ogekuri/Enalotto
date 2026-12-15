# Changelog

## [0.2.0](https://github.com/Ogekuri/Enalotto/releases/tag/v0.2.0) - 2026-12-15
### ⛰️  Features
- add execute command with Pushover credentials config and number ranking [useReq] *(execute)*
  Add the positional application command 'execute' (lotto execute): download the
  delay and frequency statistics tables over HTTPS, rank the ninety numbers with
  pure per-mille index functions, select seven numbers, and deliver the selection
  as a Pushover notification; exit 1 with one Error diagnostic on any failure.
  SRS: PRJ-011, CTN-015, DES-085..DES-089, REQ-053..REQ-076, TST-038..TST-044,
  A-14..A-16; insertion-only updates of the REQ-001 help template and DES-009
  layout; assumption bullets reformatted to pass req-srs-lint.
  Source: new modules datasets.py, ranking.py, pushover.py, execute.py; schema
  pushover section (token, user, priority) with the String parameter type;
  shared renderer support; atomic text write shared with config persistence.
  Tests: 25 new HDT tests (92 passed); req-static-check 33 OK; WORKFLOW.md and
  REFERENCES.md regenerated.
- Initial template rename.

### 🚜  Changes
- emit execute selection in descending rank order [useReq] *(ranking)*
  Emit the seven selected numbers in descending rank order (highest rank first, ties
  with the smaller number first) both in the Pushover message and in the stdout line,
  replacing the ascending order introduced by the initial port.
  SRS: REQ-071, REQ-073, REQ-075 rewritten; TST-040 and TST-042 updated.
  Source: ranking.select returns the rank-ordered list; docstrings updated.
  Tests: rank-ordered oracles (synthetic selection 36 72 8 44 80 16 52), extra tie
  assertion; 92 passed; req-static-check 33 OK; WORKFLOW.md and REFERENCES.md updated.
- BREAKING CHANGE: remove rename-me.sh with its SRS entries and tests [useReq] *(scripts)*
  Remove the one-shot template instantiation script and its whole trace:
  delete scripts/rename-me.sh and tests/test_rename_me.py; drop PRJ-010, CTN-014, DES-061..069, DES-082..084, TST-033/034/037
  from the SRS together with the rename-instantiation mapping, the
  script-only assumptions A-14/A-15, and the layout-tree entries
  drop PROC:rename-tooling and communication edge 18 from WORKFLOW.md; regenerate REFERENCES.md; reword the stale README chapter TODO


# History

- \[0.2.0\]: https://github.com/Ogekuri/Enalotto/releases/tag/v0.2.0

[0.2.0]: https://github.com/Ogekuri/Enalotto/releases/tag/v0.2.0
