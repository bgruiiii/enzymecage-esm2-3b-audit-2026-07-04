# Teacher Package: EnzymeCAGE Source Adaptation Audit

Date: 2026-07-04

This package is the second review block after the ESM-2 3B feature-generation
audit.

Question:

```text
What EnzymeCAGE source-code changes are required before the new ESM-2 3B
features can be used safely in training?
```

Boundary:

```text
No model training is approved by this package yet.
No full ESM-2 3B extraction is approved by this package yet.
This package starts with read-only source audits and will later propose exact
code/config changes.
```

Sub-audits:

```text
T2-A: feature loading and data-flow map
T2-B: ESM dimension hard-code map
T2-C: proposed source/config adaptation
T2-D: tiny loader/model dry-run plan
```
