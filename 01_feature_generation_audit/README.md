# Teacher Package: ESM-2 3B Feature-Generation Audit

Date: 2026-07-04

This package contains the teacher-facing report and compact evidence for the
first review block:

```text
Can we regenerate EnzymeCAGE-compatible ESM features using ESM-2 3B before full
extraction?
```

Main report:

```text
TEACHER_ESM3B_FEATURE_GENERATION_AUDIT_REPORT_2026-07-04.md
```

Evidence included here:

```text
local_review_copies/
  Local Codex review reports for T1-D3, T1-E, T1-F, T1-G, T1-G2.

hpc_summary_copies/
  Compact text/JSON/CSV summaries copied from the returned HPC packages.
  Large tiny feature binaries from T1-G are not duplicated here.
```

Original local returned-result roots:

```text
../03_HPC_Returned_Result_Summaries/t1c_tiny_inference
../03_HPC_Returned_Result_Summaries/t1d3_golden_index_tiny_pocket
../03_HPC_Returned_Result_Summaries/t1e_special_token_coordinate_audit
../03_HPC_Returned_Result_Summaries/t1f_untrimmed_token_identity_audit
../03_HPC_Returned_Result_Summaries/t1g_tiny_final_contract_export
../03_HPC_Returned_Result_Summaries/t1g2_saved_artifact_audit
```

Important boundary:

```text
This package does not approve full ESM-2 3B extraction or model training by
itself. Training-side EnzymeCAGE source-code adaptation for dim 1152 -> 2560 is
the next required audit block.
```
