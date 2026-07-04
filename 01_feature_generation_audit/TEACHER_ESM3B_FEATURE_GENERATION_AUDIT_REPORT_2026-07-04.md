# EnzymeCAGE ESM-2 3B Feature-Generation Audit Report

Date: 2026-07-04

## 1. Review Question

We need to replace the old EnzymeCAGE ESM-C/600M-style feature assets with
new ESM-2 3B features while preserving the EnzymeCAGE feature contract as much
as possible.

This report covers only the first review block:

```text
Can ESM-2 3B generate EnzymeCAGE-compatible sequence-level and pocket/node-level
feature assets on a strictly audited tiny sample?
```

It does not approve model training. The training-side code still needs a
separate source-code audit because the feature dimension changes from `1152` to
`2560`.

## 2. Executive Verdict

The tiny feature-generation contract is technically confirmed.

Recommended feature-generation policy, pending teacher approval:

```text
Model: esm2_t36_3B_UR50D
Representation layer: 36
Feature dim: 2560
Coordinate system: untrimmed L+2, including BOS/CLS and EOS

node_level/{UID}.npz
  key = node_feature
  shape = [L+2,2560]

protein_level/seq2feature.pkl
  key = protein sequence
  value = mean(node_feature over all L+2 rows)
  shape = [2560]

pocket_node_feature/esm_node_feature.pt
  key = UID
  value = node_feature[old-compatible golden indices]
  shape = [N_old_pocket,2560]
```

Main caveat:

```text
The old-compatible pocket indices selected exactly one BOS/CLS token in all
5 audited proteins. This appears to be part of the old accepted EnzymeCAGE
ESM-C/600M feature contract. It should be approved explicitly if we choose
strict backward compatibility.
```

Hard stop remains:

```text
Do not start full extraction or training until teacher approves this feature
contract and the training-side EnzymeCAGE source-code adaptation is audited.
```

## 3. Why The Route Changed

The earlier LucaCycle feature route was discontinued for EnzymeCAGE training.

We now do not use:

```text
LucaCycle M1
LucaCycle M2
LucaCycle concat_pooled_vec
LucaCycle labels/probabilities
```

Reason:

```text
EnzymeCAGE needs sequence-level ESM features and pocket/node-level ESM features.
M1 is already pooled to one 2560-d vector and cannot reconstruct per-token or
pocket node features. M2/concat also failed quality or provenance requirements.
```

Therefore we returned to the EnzymeCAGE feature-generation idea: directly run
an ESM model, but replace the old model with ESM-2 3B.

## 4. What Changed Relative To The Old Feature Route

Old accepted feature assets used ESM-C/600M-style vectors with dimension:

```text
old dim = 1152
```

New candidate assets use ESM-2 3B:

```text
new dim = 2560
```

The model-side extraction is standard ESM-2 logic:

```text
batch_converter(sequence)
model(..., repr_layers=[36])
representation = results["representations"][36]
```

No LucaCycle pooling, M1/M2 fusion, or Luca-specific representation is used.

The key technical change is that we must preserve the old EnzymeCAGE coordinate
contract. The old ESM-C `sequence_node` assets are not `[L,1152]`; they are:

```text
[L+2,1152]
```

They include special-token rows. T1-E proved that old `seq2feature.pkl` equals:

```text
mean(sequence_node over all L+2 rows)
```

not the mean over trimmed residue rows.

Therefore the new ESM-2 3B assets should use untrimmed `[L+2,2560]` matrices.

## 5. Audit Timeline And Findings

### T1-A / T1-A2: Code and model-load feasibility

Purpose:

```text
Confirm whether EnzymeCAGE's ESM feature-generation flow can be adapted to
ESM-2 3B and whether the HPC compute environment can load the model.
```

Finding:

```text
ESM-2 3B model = esm2_t36_3B_UR50D
repr_layer = 36
dim = 2560
```

The route is feasible on the HPC compute node. No full extraction was run.

### T1-C: Tiny ESM-2 3B inference

Purpose:

```text
Run ESM-2 3B on 5 selected proteins and inspect basic output shape.
```

Finding:

```text
Trimmed residue output [L,2560] can be generated.
```

This step was useful but later determined not to be coordinate-compatible with
the old ESM-C assets, because the old assets use `[L+2]`.

### T1-D / T1-D2: Pocket mapping concern

T1-D initially generated tiny pocket tensors from trimmed `[L,2560]` output.
T1-D2 then raised a serious concern:

```text
Using PDB residue IDs as biological sequence indices does not reproduce the old
accepted EnzymeCAGE pocket_node assets for most audited examples.
```

Important interpretation:

```text
T1-D2 did not prove the old assets were biologically corrected pocket residue
mappings. It showed that a naive residue_id - 1 correction does not match the
old accepted assets in 3/5 examples.
```

Therefore we stopped treating biological residue-ID mapping as automatically
equivalent to old EnzymeCAGE compatibility.

### T1-D3: Recover old-compatible golden row indices

Purpose:

```text
Identify the exact row indices used by the old accepted ESM-C pocket_node
assets by matching old pocket vectors back to old sequence_node rows.
```

Finding:

```text
old ESM-C pocket_node rows exactly match rows in old ESM-C sequence_node
max_vector_match_abs_diff = 0.0 for all 5 UIDs
old_count == GVP_count == recovered index count
```

T1-D3 therefore established the old-compatible/golden row-index contract.

Example recovered indices:

```text
P20903  [2,3,0,1]
Q7NL66  [14..33,0..13]
B8GXA8  [10,11,12,13,0,14,...]
Q5FRT2  [0..18]
Q6CPV1  [0..22]
```

### T1-E: Special-token coordinate audit

Purpose:

```text
Determine whether old ESM-C used [L] or [L+2] coordinates and whether ESM-2 3B
can reproduce an untrimmed [L+2] coordinate system.
```

Finding:

```text
Old ESM-C sequence_node rows = sequence_length + 2
Old seq2feature equals mean over all L+2 rows
ESM-2 3B can produce untrimmed [L+2,2560]
```

Therefore the correct old-compatible replacement is untrimmed `[L+2,2560]`, not
trimmed `[L,2560]`.

### T1-F: Token identity of old-compatible pocket indices

Purpose:

```text
Ask what tokens are selected by the old-compatible/golden indices in the new
ESM-2 3B untrimmed [L+2] coordinate system.
```

Finding:

```text
Each of the 5 audited proteins selects exactly:
  1 BOS/CLS token
  0 EOS tokens
  remaining rows are residue tokens
```

Examples:

```text
P20903  DN<BOS/CLS>S
Q7NL66  QSSFDLQSLTIPAGLDYRIS<BOS/CLS>MYRPFLEHLQQKL
Q5FRT2  <BOS/CLS>MVTSCCSGSMSEAGHILD
Q6CPV1  <BOS/CLS>MVIASLESTHAISTSIVLSSDL
```

This is the most important teacher-review caveat.

Interpretation:

```text
If the goal is strict compatibility with old accepted EnzymeCAGE ESM-C/600M
features, we should reproduce this behavior, including BOS/CLS where the old
row contract selects it.

If the goal is biologically corrected pocket residues, we should not silently
make that change. It would be a new feature definition and would require
teacher approval as a deliberate departure from the old EnzymeCAGE assets.
```

### T1-G / T1-G2: Tiny final-contract export and saved-artifact audit

T1-G generated the final three-part output on the same 5 proteins:

```text
node_level/{UID}.npz
protein_level/seq2feature.pkl
pocket_node_feature/esm_node_feature.pt
```

T1-G initially returned `T1G_BLOCKED` because one full-node repeat-inference
comparison for Q5FRT2 slightly exceeded `1e-5`:

```text
Q5FRT2 full node max_abs = 1.1444091796875e-05
```

T1-G2 then audited the saved artifacts without rerunning ESM inference.

T1-G2 passed:

```text
status = T1G2_PASS_PENDING_LOCAL_REVIEW
selected_uid_count = 5
blockers = []
no_inference_executed = true
no_training_executed = true
```

Hard checks:

```text
seq2feature_vs_node_mean_max_abs_diff = 0.0 for all 5 UIDs
pocket_vs_node_slice_max_abs_diff = 0.0 for all 5 UIDs
pocket_vs_t1e_max_abs_diff <= 4.76837158203125e-06 for all 5 UIDs
```

The Q5FRT2 full-node difference is retained as a warning only:

```text
1 non-pocket full-node element from independent GPU inference exceeded 1e-5.
The saved pocket and seq2feature contracts still passed.
```

## 6. Final Proposed Feature Contract

If teacher approves strict old-feature compatibility, full extraction should
generate:

```text
feature/protein/ESM2_3B/node_level/{UID}.npz
  key = node_feature
  dtype = float32
  shape = [L+2,2560]
  coordinate 0 = BOS/CLS
  coordinates 1..L = sequence residues
  coordinate L+1 = EOS

feature/protein/ESM2_3B/protein_level/seq2feature.pkl
  key = protein sequence
  value = mean(node_feature, axis=0)
  shape = [2560]

feature/protein/ESM2_3B/pocket_node_feature/esm_node_feature.pt
  key = UID
  value = node_feature[old-compatible golden indices]
  shape = [N_old_pocket,2560]
```

This contract intentionally follows old EnzymeCAGE ESM-C asset behavior rather
than introducing a new biological residue-ID correction.

## 7. What Teacher Needs To Decide

Please review and approve one of the following:

```text
Option A: strict backward compatibility
  Use old-compatible golden row indices on untrimmed [L+2] ESM-2 3B matrices.
  This may include BOS/CLS in pocket tensors, as observed in the old contract.

Option B: biologically corrected pocket residues
  Redefine pocket extraction to use corrected residue/sequence mapping and
  likely exclude BOS/EOS. This is not the same as the old accepted ESM-C input
  and requires a separate validation plan.
```

Our recommendation for minimizing integration risk is Option A, because it
matches the old accepted EnzymeCAGE feature contract.

## 8. Evidence Locations

This teacher package:

```text
custom/docs/enzyme_feature_expansion/ENZYMECAGE_LUCAPCYCLE_MODEL_TRAINING_RUN_2026-07-01/10_Teacher_ESM3B_Feature_Audit_Package_2026-07-04
```

Local review copies:

```text
local_review_copies/P0_ESM3B_T1D3_GOLDEN_INDEX_TINY_POCKET_LOCAL_REVIEW_2026-07-04.md
local_review_copies/P0_ESM3B_T1E_SPECIAL_TOKEN_COORDINATE_LOCAL_REVIEW_2026-07-04.md
local_review_copies/P0_ESM3B_T1F_UNTRIMMED_TOKEN_IDENTITY_LOCAL_REVIEW_2026-07-04.md
local_review_copies/P0_ESM3B_T1G_TINY_FINAL_CONTRACT_EXPORT_LOCAL_REVIEW_2026-07-04.md
local_review_copies/P0_ESM3B_T1G2_SAVED_ARTIFACT_LOCAL_REVIEW_2026-07-04.md
```

Compact HPC returned-summary copies:

```text
hpc_summary_copies/t1d3_golden_index_tiny_pocket/
hpc_summary_copies/t1e_special_token_coordinate_audit/
hpc_summary_copies/t1f_untrimmed_token_identity_audit/
hpc_summary_copies/t1g_tiny_final_contract_export/
hpc_summary_copies/t1g2_saved_artifact_audit/
```

Original HPC paths reported inside the returned packages:

```text
/public/home/acfbwjsi7s/enzymecage_lucapcycle_adapter_data_2026-06-30/p0_esm3b_feature_regen_audits_20260703/t1d3_golden_index_tiny_pocket/return_package
/public/home/acfbwjsi7s/enzymecage_lucapcycle_adapter_data_2026-06-30/p0_esm3b_feature_regen_audits_20260703/t1e_special_token_coordinate_audit/return_package
/public/home/acfbwjsi7s/enzymecage_lucapcycle_adapter_data_2026-06-30/p0_esm3b_feature_regen_audits_20260703/t1f_untrimmed_token_identity_audit/return_package
/public/home/acfbwjsi7s/enzymecage_lucapcycle_adapter_data_2026-06-30/p0_esm3b_feature_regen_audits_20260703/t1g_tiny_final_contract_export/return_package
/public/home/acfbwjsi7s/enzymecage_lucapcycle_adapter_data_2026-06-30/p0_esm3b_feature_regen_audits_20260703/t1g2_saved_artifact_audit/return_package
```

## 9. Remaining Work Before Full Run

The feature-generation audit is complete for the 5-UID tiny sample, but full
extraction should wait for the next review block.

Next required audit:

```text
EnzymeCAGE training/source-code adaptation for ESM dimension 1152 -> 2560.
```

Questions to answer in the next source-code audit:

```text
1. Where is the ESM feature dimension hard-coded?
2. Which loaders consume seq2feature.pkl and esm_node_feature.pt?
3. Does preprocessing expect old 1152-d tensors?
4. Does model initialization have fixed Linear/GVP dimensions?
5. Does checkpoint/config logic assume the old ESM-C path or dim?
6. Can a tiny training/data-loading dry run consume the new 2560-d features?
```

Only after that second block passes should we proceed to full ESM-2 3B feature
generation and model training.
