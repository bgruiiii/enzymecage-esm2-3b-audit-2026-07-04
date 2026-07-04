# P0 ESM-3B T1-D3 Golden-Index Tiny Pocket Local Review

Date: 2026-07-04

Reviewed returned HPC package:

```text
/home/a/EnzymeCAGE/custom/docs/enzyme_feature_expansion/ENZYMECAGE_LUCAPCYCLE_MODEL_TRAINING_RUN_2026-07-01/03_HPC_Returned_Result_Summaries/t1d3_golden_index_tiny_pocket
```

## Verdict

```text
P0_ESM3B_T1D3_LOCAL_PASS_FOR_REPLICATING_OLD_ESMC_POCKET_NODE
```

T1-D3 passes for this specific question:

```text
Can we reproduce the same pocket-row selection used by the old accepted
ESM-C/600M pocket_node assets?
```

Answer:

```text
Yes. The old ESM-C pocket_node files exactly match rows recovered from old
ESM-C sequence_node files, and those recovered rows match T1-D/T1-D2 current
mapping, not the residue_id - 1 legacy mapping.
```

This does not prove the old ESM-C pocket_node assets are biologically correct
residue_id mappings. It proves what the old accepted training input actually
did.

## Returned Status

```text
status = T1D3_PASS_GOLDEN_INDEX_CORRECTED_TINY_POCKET
host = f13r4n00
selected_uid_count = 5
blockers = []
stderr = empty for Slurm job 116414076
```

The returned package also contains a stale `logs/t1d3_run.err` from an earlier
login-node attempt with a bad Torch/HIP environment. This is not the executed
Slurm job result. The real Slurm job has `logs/t1d3_116414076.err` size 0.

## Core Evidence

For all 5 UIDs:

```text
old ESM-C pocket_node row exactly matched old ESM-C sequence_node row
max_vector_match_abs_diff = 0.0
all_vector_matches_unique = true
old_count == GVP_count == recovered index count
corrected ESM-3B pocket tensor shape = [N,2560]
```

Per UID:

```text
P20903  old=4  gvp=4  shape=[4,2560]   golden=[2,3,0,1]
Q7NL66  old=34 gvp=34 shape=[34,2560]  golden=[14..33,0..13]
B8GXA8  old=33 gvp=33 shape=[33,2560]  golden=[10,11,12,13,0,14,...]
Q5FRT2  old=19 gvp=19 shape=[19,2560]  golden=[0..18]
Q6CPV1  old=23 gvp=23 shape=[23,2560]  golden=[0..22]
```

These golden indices match T1-D2 `current_indices_first20` for every UID
checked locally, and do not match T1-D2 `legacy_indices_first20`.

## Interpretation

T1-D2 correctly raised a biological-residue concern, but its conclusion that
T1-D should be rejected for old-asset compatibility was too strong.

T1-D3 shows:

```text
For reproducing old accepted ESM-C/600M training inputs:
  T1-D current mapping is the matching mapping.

For residue_id - 1 / biological full-sequence residue mapping:
  not proven and not equivalent to old accepted ESM-C assets.
```

So "who did right" depends on the target:

```text
Target = match old EnzymeCAGE ESM-C/600M pocket_node contract:
  T1-D/T1-D3 mapping is right.

Target = rebuild biologically true pocket residues from structure residue ids:
  still unresolved; T1-D2 showed residue_id - 1 only works for 2/5 examples.
```

## Important Special-Token Caveat

Old ESM-C `sequence_node` shapes are `sequence_length + 2`:

```text
P20903 20 -> 22
Q7NL66 244 -> 246
B8GXA8 331 -> 333
Q5FRT2 427 -> 429
Q6CPV1 1000 -> 1002
```

This suggests the old ESM-C raw `sequence_node` coordinate system includes two
extra token rows, while the T1-C ESM-2 3B matrix is explicitly BOS/EOS-trimmed
to `[L,2560]`.

Therefore T1-D3 should be interpreted narrowly:

```text
It recovers the numeric row indices used by old accepted ESM-C pocket_node.
It does not prove those numeric indices correspond to true biological residue
positions in a trimmed ESM-2 [L] matrix.
```

If the teacher's requirement is strict backwards compatibility with the
existing EnzymeCAGE 600M assets, use the T1-D/T1-D3 mapping. If the requirement
is corrected biological pocket residues, request teacher approval because that
would intentionally depart from the old training input.

## Not Interaction-Stage Work

This is not produced by the EnzymeCAGE interaction module. The interaction
model only consumes:

```text
data['protein'].esm_node_feature
```

after preprocessing. The row selection happened before training, in the saved
feature assets:

```text
*_esm_c_sequence_node.npz
*_esm_c_pocket_node.npy
feature/protein/ESM-C_600M/pocket_node_feature/esm_node_feature.pt
```

## Next Recommended Step

Before full extraction, do one tiny confirmation job:

```text
Compare T1-D sample_esm_node_feature.pt and T1-D3 corrected_sample_esm_node_feature.pt
for the same 5 UIDs; require max_abs_diff = 0.0 and same shapes.
```

If identical, we can accept the simpler T1-D style implementation as the
backwards-compatible pocket extraction rule for ESM-3B.

