# P0 ESM-3B T1-G2 Saved-Artifact Local Review

Date: 2026-07-04

Reviewed returned HPC package:

```text
/home/a/EnzymeCAGE/custom/docs/enzyme_feature_expansion/ENZYMECAGE_LUCAPCYCLE_MODEL_TRAINING_RUN_2026-07-01/03_HPC_Returned_Result_Summaries/t1g2_saved_artifact_audit
```

## Verdict

```text
P0_ESM3B_T1G2_LOCAL_PASS_FINAL_CONTRACT_TINY_ARTIFACTS_CONFIRMED
```

T1-G2 passes local review for the saved-artifact question.

This means the 5-UID tiny ESM-2 3B final-contract artifacts saved by T1-G are
internally consistent:

```text
node_level/{UID}.npz
  node_feature = [L+2,2560]

protein_level/seq2feature.pkl
  value = mean(saved node_feature over all L+2 rows)

pocket_node_feature/esm_node_feature.pt
  value = saved node_feature[old-compatible golden indices]
```

T1-G2 did not run ESM inference and did not run training.

## Returned Status

```text
status = T1G2_PASS_PENDING_LOCAL_REVIEW
host = f13r4n00
selected_uid_count = 5
blockers = []
stderr size = 0
no_inference_executed = true
no_training_executed = true
torch_version = 1.13.1
```

Returned package includes:

```text
p0_esm3b_t1g2_saved_artifact_audit.json
P0_ESM3B_T1G2_SAVED_ARTIFACT_AUDIT.md
outputs/saved_artifact_audit_detail.csv
logs/t1g2_116459678.out
logs/t1g2_116459678.err
scripts/esm3b_t1g2_saved_artifact_audit.py
scripts/run_t1g2_saved_artifact_audit.sbatch
```

## Core Evidence

All 5 UIDs passed:

```text
P20903  node=[22,2560]    pocket=[4,2560]   BOS=1  EOS=0  residues=3
Q7NL66  node=[246,2560]   pocket=[34,2560]  BOS=1  EOS=0  residues=33
B8GXA8  node=[333,2560]   pocket=[33,2560]  BOS=1  EOS=0  residues=32
Q5FRT2  node=[429,2560]   pocket=[19,2560]  BOS=1  EOS=0  residues=18
Q6CPV1  node=[1002,2560]  pocket=[23,2560]  BOS=1  EOS=0  residues=22
```

Hard contract checks:

```text
seq2feature_vs_node_mean_max_abs_diff = 0.0 for all 5 UIDs
pocket_vs_node_slice_max_abs_diff = 0.0 for all 5 UIDs
pocket_vs_t1e_max_abs_diff <= 4.76837158203125e-06 for all 5 UIDs
```

This directly confirms that the saved `.pt` pocket feature file equals
`saved_node[golden_indices]`, including Q5FRT2.

## Q5FRT2 Warning

T1-G2 preserves the T1-G repeat-inference observation as a warning:

```text
full_node_repeat_inference_delta:Q5FRT2:1.14441e-05
```

Detailed metrics:

```text
Q5FRT2 full_node_vs_t1e_max_abs_diff = 1.1444091796875e-05
Q5FRT2 full_node_vs_t1e_mean_abs_diff = 2.958082632176229e-07
Q5FRT2 full_node elements > 1e-5 = 1
Q5FRT2 pocket_vs_t1e_max_abs_diff = 3.814697265625e-06
```

This does not block the final-contract saved-artifact audit because:

```text
1. Q5FRT2 saved pocket equals saved_node[golden_indices] exactly;
2. Q5FRT2 saved pocket matches T1-E pocket within 1e-5;
3. Q5FRT2 seq2feature equals mean(saved node over L+2) exactly;
4. the full-node difference is one non-pocket element from independent GPU
   inference, tracked as a reproducibility metric only.
```

## Script Review

The T1-G2 script is appropriate for this audit because it:

```text
1. does not import esm and does not load an ESM model;
2. loads T1-G node_level `.npz` files;
3. loads T1-G `seq2feature.pkl`;
4. loads T1-G `pocket_node_feature/esm_node_feature.pt` with torch;
5. loads T1-D3 golden indices;
6. verifies pocket `.pt` tensors against saved_node[golden_indices];
7. verifies seq2feature values against saved node means;
8. compares saved pocket tensors to T1-E untrimmed pocket tensors within 1e-5;
9. records full-node T1G-vs-T1E repeat-inference deltas as warnings/metrics.
```

Local JSON pass-criteria check also passed:

```text
t1g2_json_pass_criteria_ok
```

## Decision

The tiny final-contract ESM-2 3B export is now technically confirmed for the
5-UID sample.

The full ESM-2 3B generation plan may use this output contract:

```text
feature/protein/ESM2_3B/node_level/{UID}.npz
  key = node_feature
  shape = [L+2,2560]

feature/protein/ESM2_3B/protein_level/seq2feature.pkl
  key = protein sequence
  value = mean(node_feature over all L+2 rows)
  shape = [2560]

feature/protein/ESM2_3B/pocket_node_feature/esm_node_feature.pt
  key = UID
  value = node_feature[old-compatible golden indices]
  shape = [N_old_pocket,2560]
```

Important caveat for the teacher-facing report:

```text
The old-compatible pocket indices select exactly one BOS/CLS token in each of
the 5 audited examples. This is required for strict compatibility with the old
accepted EnzymeCAGE ESM-C/600M feature contract, but it should not be described
as a biologically corrected pocket-residue mapping.
```

## Next Step

Prepare the teacher-facing technical report and the full-run extraction plan.
The next technical risk to audit after feature generation is the EnzymeCAGE
training-side dimension change:

```text
old ESM-C/600M dim = 1152
new ESM-2 3B dim = 2560
```

That should be handled as the next separate review step before starting model
training.
