# Online Resource 1 — Reproducing the frozen evidence

Article: Finite pinwheel scheduling with bounded cut surplus
Journal: Annals of Operations Research (proposed)
Version: final bounded review revision, 2 December 2026. Creator metadata, affiliation, contact and licensing must be confirmed separately before deposit.

Rights: no public reuse license has been authorized. Confirm rights and any redistribution terms before submission or public deposit. The JSON and text files in `results/` are historical generated outputs; the scripts generate synthetic test instances and do not use external data.


Python 3; no GPU, external data or network needed. `duplicate_dp.py` solves 2-Visits and returns zero-based task IDs in chronological order. `event_dp.py` solves PM and returns triples `(primary, deadline, target)`. `None` means infeasible. For worst-case deterministic complexity the proof uses balanced trees; these reference implementations use Python dictionaries. The Python version used in the historical runs was not captured in the retained logs.

From this folder run:

```sh
python verify_dp.py
python audit.py
python verify_event.py
```

The tests use fixed seeds, exact chronological oracles, exact permutation enumeration and explicit witness checks. The scripts write JSON next to themselves; compare with the frozen copies in `results/`, ignoring timing. Saved records are not independent human reviews. No tests were rerun in assembling this review package.

| Saved evidence | Scope |
|---|---|
| `verification.json`, `verify_run.txt` | 32,360 exhaustive small 2-Visits cases with chronological DFS; 200 generated structural cases, of which 100 also use assignment enumeration. Positive witnesses checked. |
| `audit_results.json`, `audit_run.txt` | 5,228 small chronological exact-cover comparisons, 200 large-binary cases, six constructive family witnesses (24–768 tasks), and 12 examples for the FPT shortcut obstructions. |
| `event_results.json`, `event_run.txt` | 19,625 small PM cases and 500 paired shifted/unshifted comparisons (1,000 additional cases), against full-permutation enumeration. |
| `crosscheck.json`, `crosscheck_run.txt` | Chronological MILP cross-check: 20 bounded cases, 13 conclusive statuses agreeing with DP, seven inconclusive. Saved positive witnesses and statuses are provided; numerical solver infeasibility status is not a formal proof certificate. |
| `crosscheck_partial_timeout.txt` | Earlier interrupted MILP run, with aggregate log only, not counted as fully archived per-instance evidence. |

The optional MILP scripts (`crosscheck.py`, `crosscheck_full_attempt.py`) require NumPy and SciPy with `scipy.optimize.milp` (HiGHS); historical dependency versions were not recorded. They are retained for transparency, not necessary for proof verification. Only rerun the bounded version if useful (`python crosscheck.py`); timeouts can vary. The full attempt was interrupted and is included to preserve the failure record.

Counts are checks, not independent experimental samples, and the small-case ranges overlap across scripts. No observed discrepancy is recorded in the retained comparisons. Prior CPU timing was not fully metered. The theoretical result does not rely on a solver, random testing or timing claims. Proofs and code were prepared with AI assistance; no human external validation has occurred.

This archive contains code and frozen generated outputs, not the manuscript, author declarations or internal review records. No additional scientific experiments were performed during the final revision. The forward-assignment count in Proposition 4 is established analytically; no new numerical evidence is required. Historical MILP attempts remain archived for transparency, although they are not discussed in the manuscript.
