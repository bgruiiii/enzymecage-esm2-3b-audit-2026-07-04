# P0 ESM-3B T1-F Untrimmed Token Identity Local Review

Date: 2026-07-04

Reviewed returned HPC package:

```text
/home/a/EnzymeCAGE/custom/docs/enzyme_feature_expansion/ENZYMECAGE_LUCAPCYCLE_MODEL_TRAINING_RUN_2026-07-01/03_HPC_Returned_Result_Summaries/t1f_untrimmed_token_identity_audit
```

## Verdict

```text
P0_ESM3B_T1F_LOCAL_PASS_TOKEN_IDENTITY_CONFIRMED_WITH_BOS_INCLUDED
```

T1-F passes for the narrow audit question:

```text
When the old-compatible/golden pocket row indices are applied to untrimmed
ESM-2 3B [L+2,2560] matrices, which tokens are selected?
```

Answer:

```text
For all 5 sampled UIDs, the old-compatible pocket row selection includes
exactly 1 BOS/CLS token, 0 EOS tokens, and the remaining rows are residue
tokens.
```

This confirms the coordinate interpretation from T1-E. It also exposes an
important compatibility caveat: reproducing the old accepted EnzymeCAGE ESM-C
pocket input means reproducing a pocket tensor that includes BOS/CLS for these
sampled proteins. That is an old-input compatibility result, not a biological
claim that BOS/CLS is a real pocket residue.

## Returned Status

```text
status = T1F_PASS_PENDING_LOCAL_REVIEW
host = f13r4n00
selected_uid_count = 5
stderr size = 0
blockers = []
warnings = []
no_inference_executed = true
no_training_executed = true
```

Returned package includes:

```text
p0_esm3b_t1f_untrimmed_token_identity_audit.json
P0_ESM3B_T1F_UNTRIMMED_TOKEN_IDENTITY_AUDIT.md
outputs/selected_token_identity_by_uid.csv
outputs/selected_token_identity_detail.csv
logs/t1f_116459112.out
logs/t1f_116459112.err
scripts/esm3b_t1f_untrimmed_token_identity_audit.py
scripts/run_t1f_untrimmed_token_identity_audit.sbatch
```

## Core Evidence

Per-UID token identity summary:

```text
P20903  L=20    golden=4   BOS=1  EOS=0  residues=3
Q7NL66  L=244   golden=34  BOS=1  EOS=0  residues=33
B8GXA8  L=331   golden=33  BOS=1  EOS=0  residues=32
Q5FRT2  L=427   golden=19  BOS=1  EOS=0  residues=18
Q6CPV1  L=1000  golden=23  BOS=1  EOS=0  residues=22
```

The selected token strings reported by T1-F make the special-token inclusion
explicit:

```text
P20903  DN<BOS/CLS>S
Q7NL66  QSSFDLQSLTIPAGLDYRIS<BOS/CLS>MYRPFLEHLQQKL
B8GXA8  GLVG<BOS/CLS>DIGGTNAMRFALVDGNEHFDGQDPSGGL
Q5FRT2  <BOS/CLS>MVTSCCSGSMSEAGHILD
Q6CPV1  <BOS/CLS>MVIASLESTHAISTSIVLSSDL
```

Tensor consistency checks:

```text
sliced_untrimmed_node_vs_t1e_untrimmed_pt_max_abs_diff = 0.0 for all 5 UIDs
t1d_vs_t1d3_max_abs_diff = 0.0 for all 5 UIDs
t1e_untrimmed_vs_t1d_trimmed_max_abs_diff = 2.56 to 3.92
```

Interpretation:

```text
1. T1-E untrimmed pocket tensor is exactly untrimmed_node[golden_indices].
2. T1-D and T1-D3 are numerically identical to each other.
3. The untrimmed-coordinate pocket tensor is materially different from the
   earlier trimmed-coordinate T1-D tensor, so trimmed T1-D must not be used as
   the final old-compatible 3B pocket output.
```

## Script Review

The T1-F script is appropriate for this diagnostic because it:

```text
1. loads selected UIDs and sequences from T1-C;
2. loads golden indices from T1-D3;
3. loads untrimmed [L+2,2560] node matrices from T1-E;
4. classifies index 0 as BOS/CLS, index L+1 as EOS, and 1..L as residues;
5. verifies untrimmed_node[golden_indices] exactly equals the T1-E untrimmed
   pocket tensor;
6. performs no model inference and no training.
```

Boundary of what it proves:

```text
T1-F proves token identity and tensor slicing consistency under the old-
compatible/golden index contract. It does not prove that the old-compatible
indices are biologically corrected pocket residue IDs.
```

## Decision For ESM-2 3B Regeneration

For strict compatibility with the old accepted EnzymeCAGE ESM-C/600M feature
contract, the final 3B extraction should remain:

```text
node_level/{UID}.npz
  key = node_feature
  shape = [L+2,2560]

protein_level/seq2feature.pkl
  key = protein sequence
  value = mean(node_feature over all L+2 rows)
  shape = [2560]

pocket_node_feature/esm_node_feature.pt
  key = UID
  value = node_feature[old-compatible/golden indices]
  shape = [N_old_pocket,2560]
```

This means the final old-compatible 3B pocket tensors may include BOS/CLS if
the old accepted ESM-C assets did so for that protein. We should state this
plainly in the teacher-facing report.

## Residual Risk

The audit covers 5 sampled UIDs. Before full extraction, do one final tiny
end-to-end export using the final contract and verify the three output families
together:

```text
1. node_level shapes are [L+2,2560];
2. seq2feature equals mean over all [L+2] rows;
3. pocket_node_feature equals untrimmed_node[golden_indices];
4. pocket counts match old ESM-C/GVP counts;
5. no trimmed [L,2560] pocket output is used as the final artifact.
```

Recommended next step:

```text
T1-G tiny final-contract export and audit.
```
