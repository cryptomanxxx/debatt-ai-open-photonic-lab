# Research plan — historical merge evidence (batch A)

The manifest green check means a scoped implementation or evidence archive was merged, not that every scientific gate of the original roadmap phase passed. The full roadmap remains authoritative. Verified merged PRs and their changed files were inspected, and current result archives were checked for G-001, G-002, M-001 and W-002A. No experiment was rerun.

| Milestone | PR | Evidence | Remaining boundary |
|---|---|---|---|
| OPA-G-001 | #262 | `results/opa-g-001/result.json`, CSV and provenance; 30/30 checks | Numerical only |
| OPA-G-002 | #266 | `results/opa-g-002-source/result.json`, CSV and provenance; 8/8 checks; supplementary audit builds on #264 | No author-confirmed erratum or optical encoding claim |
| OPA-M-001 | #257 | `research/OPA-M-001.md`, `results/opa-m-001/result.json`, CSV, provenance and implementation | Initial analytical model only; matched measured electronic calibration remains open |
| OPA-W-001 | #312 | `research/OPA-W-001.md` initial evidence and comparison contract | Not material qualification or fabrication |
| OPA-W-002A | #314 | `results/ci-originals/opa-w-002a/45900743025-15156101360/result.json` and archive provenance; implementation #313 | Conditional screen: 275/1800 four-bit panels pass, 1525 fail; physical retention, write energy, endurance and material fit unverified |

47 other manifest entries remain unmapped in this batch; this is not evidence that they are unimplemented. Subsequent batches should retain separate implementation, archive and physical validation boundaries, including negative outcomes. The manifest currently supports one PR per milestone and at most 24 distinct PR references, so richer evidence mappings and a bounded retrieval strategy are needed before exhaustive coverage. No local CI execution in this increment.
