# P0 ESM-3B T1-G Tiny Final-Contract Export Local Review

Date: 2026-07-04

Reviewed returned HPC package:

```text
/home/a/EnzymeCAGE/custom/docs/enzyme_feature_expansion/ENZYMECAGE_LUCAPCYCLE_MODEL_TRAINING_RUN_2026-07-01/03_HPC_Returned_Result_Summaries/t1g_tiny_final_contract_export
```

## Verdict

```text
P0_ESM3B_T1G_LOCAL_BLOCKED_NEEDS_T1G2_ARTIFACT_AUDIT
```

Do not mark T1-G as passed yet.

The returned job status is correctly blocked:

```text
status = T1G_BLOCKED
blockers = ["uid_failed:Q5FRT2"]
```

The block is caused by one strict reproducibility check:

```text
Q5FRT2 saved node differs from T1-E full untrimmed node:
max_abs = 1.1444091796875e-05
threshold = 1e-5
```

This is only slightly above the threshold and appears consistent with tiny
repeat-inference floating point variation, not a coordinate-system failure.
However, because the T1-G status is blocked and the CSV report omits Q5FRT2,
this returned package must not be used as the final accepted tiny export.

## What Passed

The following 4 UIDs passed all T1-G internal checks:

```text
P20903  node=[22,2560]    pocket=[4,2560]   BOS=1  EOS=0  residues=3
Q7NL66  node=[246,2560]   pocket=[34,2560]  BOS=1  EOS=0  residues=33
B8GXA8  node=[333,2560]   pocket=[33,2560]  BOS=1  EOS=0  residues=32
Q6CPV1  node=[1002,2560]  pocket=[23,2560]  BOS=1  EOS=0  residues=22
```

For these UIDs:

```text
pocket_vs_saved_node_slice_max_abs_diff = 0.0
seq2feature_vs_saved_node_mean_max_abs_diff = 0.0
pocket_vs_t1e_max_abs_diff <= 4.76837158203125e-06
node_vs_t1e_max_abs_diff <= 7.212162017822266e-06
```

## Q5FRT2 Details

Although Q5FRT2 is marked FAIL in the T1-G JSON, the returned package does
contain its saved node file:

```text
outputs/feature/protein/ESM2_3B/node_level/Q5FRT2.npz
```

Local numpy/pickle checks confirm:

```text
Q5FRT2 node shape = [429,2560]
expected shape = [427+2,2560]
seq2feature value equals mean(saved node over all L+2 rows)
```

Local comparison against T1-E untrimmed node shows:

```text
Q5FRT2 full node max_abs = 1.1444091796875e-05
Q5FRT2 full node mean_abs = 2.958082632176229e-07
Q5FRT2 full node elements > 1e-5 = 1 / 1098240
```

Local comparison of the actual golden-index pocket slice shows:

```text
Q5FRT2 pocket slice max_abs vs T1-E = 3.814697265625e-06
Q5FRT2 pocket slice elements > 1e-5 = 0
Q5FRT2 pocket shape = [19,2560]
```

This means the failing full-node reproducibility check did not affect the
old-compatible pocket rows for Q5FRT2 in this sample.

## Local Checks Performed

Local checks that did not require torch:

```text
node_file_count = 5
seq2feature.pkl count = 5
all node_level files have expected [L+2,2560] shape
all seq2feature values equal mean(node_feature over all L+2 rows)
all node_level files compare against T1-E with only small float-level deltas
all golden-index pocket slices compare against T1-E within 1e-5
```

Per-node T1G-vs-T1E local comparison:

```text
B8GXA8  max_abs=0.0                  mean_abs=0.0
P20903  max_abs=3.814697265625e-06   mean_abs=1.5120716057026584e-07
Q5FRT2  max_abs=1.1444091796875e-05  mean_abs=2.958082632176229e-07
Q6CPV1  max_abs=0.0                  mean_abs=0.0
Q7NL66  max_abs=7.212162017822266e-06 mean_abs=3.833161770216975e-07
```

Per-pocket-slice T1G-vs-T1E local comparison:

```text
B8GXA8  max_abs=0.0
P20903  max_abs=9.5367431640625e-07
Q5FRT2  max_abs=3.814697265625e-06
Q6CPV1  max_abs=0.0
Q7NL66  max_abs=4.76837158203125e-06
```

Local limitation:

```text
The local environment has no torch module, so esm_node_feature.pt could not be
independently deserialized here. The HPC script did reload the .pt and reported
the saved pocket key count as 5, with no saved_pocket_pt_* blocker.
```

## Script/Report Issue

The T1-G script saves Q5FRT2 node/protein/pocket artifacts before running the
T1E full-node threshold check. When that check fails, it records Q5FRT2 as
FAIL and omits Q5FRT2 from `tiny_final_contract_export_detail.csv`, even though
the returned artifact files include Q5FRT2.

This makes the returned package internally awkward:

```text
JSON status says Q5FRT2 FAIL.
detail CSV contains only 4 PASS rows.
saved node_level contains 5 files.
seq2feature.pkl contains 5 entries.
esm_node_feature.pt was reported by HPC as containing 5 entries.
```

Therefore the package should be treated as diagnostic evidence only, not as a
clean accepted tiny final-contract export.

## Interpretation

T1-G does not invalidate the final ESM-2 3B contract.

The evidence still supports the intended final contract:

```text
node_level/{UID}.npz
  node_feature shape = [L+2,2560]

protein_level/seq2feature.pkl
  value = mean(node_feature over all L+2 rows)

pocket_node_feature/esm_node_feature.pt
  value = node_feature[old-compatible golden indices]
```

The T1-G block is most likely due to an overly strict hard comparison between
two independent GPU inference runs over the full node matrix. Full-node
T1G-vs-T1E equality should be reported as a reproducibility metric, not used as
the decisive final-contract pass criterion at exactly `1e-5`.

## Required Next Step

Run T1-G2 as a saved-artifact audit, preferably without rerunning ESM inference:

```text
1. load the T1-G saved node_level files;
2. load T1-G seq2feature.pkl;
3. load T1-G pocket_node_feature/esm_node_feature.pt;
4. load T1-D3 golden indices;
5. verify all 5 UIDs are present in every artifact;
6. verify node shapes are [L+2,2560];
7. verify seq2feature equals mean(saved node over all L+2 rows);
8. verify pocket .pt equals saved_node[golden_indices] exactly or within
   torch/numpy serialization tolerance;
9. compare pocket slices to T1-E and require max_abs <= 1e-5;
10. report full-node T1G-vs-T1E max/mean/count metrics without blocking on the
    single Q5FRT2 non-pocket element above 1e-5.
```

Only if T1-G2 passes cleanly should we mark the tiny final-contract export
ready for teacher report and full-run planning.
