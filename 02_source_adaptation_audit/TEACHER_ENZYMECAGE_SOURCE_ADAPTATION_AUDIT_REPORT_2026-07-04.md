# EnzymeCAGE Source Adaptation Audit Report For ESM-2 3B

Date: 2026-07-04

## 1. Review Question

The ESM-2 3B feature-generation audit has confirmed a tiny feature contract:

```text
seq2feature.pkl value shape = [2560]
esm_node_feature.pt value shape = [N_pocket,2560]
```

This source-code audit asks:

```text
Can the current EnzymeCAGE training code consume these 2560-d ESM-2 3B features
without modification?
```

Answer:

```text
No. Source/config changes are required before training.
```

## 2. Executive Verdict

```text
T2_SOURCE_AUDIT_BLOCKED_UNTIL_DIMENSION_ADAPTATION_PATCH_AND_TINY_DRY_RUN
```

The current source code is still configured for:

```text
ESM-C_600M -> 1152
esm2_t33_650M_UR50D -> 1280
```

It does not recognize:

```text
esm2_t36_3B_UR50D -> 2560
```

Therefore:

```text
1. If config uses esm_model: esm2_t36_3B_UR50D, EnzymeCAGE raises ValueError.
2. If config keeps esm_model: ESM-C_600M while pointing to 2560-d features,
   the model builds 1152-d layers and will fail in forward().
```

## 3. What Has Been Audited So Far

Detailed reports:

```text
local_source_audits/T2A_FEATURE_LOADING_DATAFLOW_LOCAL_AUDIT_2026-07-04.md
local_source_audits/T2B_ESM_DIMENSION_HARDCODE_LOCAL_AUDIT_2026-07-04.md
local_source_audits/T2C_PROPOSED_SOURCE_ADAPTATION_PLAN_2026-07-04.md
```

Source line excerpts:

```text
source_reference_manifests/T2A_SOURCE_LINE_EXCERPTS.txt
source_reference_manifests/T2B_DIMENSION_SOURCE_LINE_EXCERPTS.txt
```

## 4. Current ESM Dataflow

Training entry:

```text
train.py
  -> create_geometric_dataset(...)
  -> GeometricDataset
  -> EnzymeCAGE.forward(...)
```

Current training consumes two ESM feature families:

```text
1. Sequence-level ESM vector
   config key: esm_mean_feature
   file: protein_level/seq2feature.pkl
   key type: protein sequence
   model field: data.esm_feature
   model use: final all_features/MLP branch

2. Pocket/node-level ESM tensor
   config key: esm_node_feature
   file: pocket_node_feature/esm_node_feature.pt
   key type: UID
   model field: data['protein'].esm_node_feature
   model use: concatenated with GVP node output before enzyme attention
```

Both must be 2560-d for ESM-2 3B.

## 5. Required Source Changes

### 5.1 Add ESM-2 3B Dimension Support

Recommended in `enzymecage/model.py`:

```python
ESM_MODEL_DIMS = {
    "ESM-C_600M": 1152,
    "esm2_t33_650M_UR50D": 1280,
    "esm2_t36_3B_UR50D": 2560,
    "ESM2_3B": 2560,
}
```

Then resolve:

```python
self.esm_dim = resolve_esm_dim(esm_model)
```

This allows EnzymeCAGE to build:

```text
enzyme node attention input = 2560 + 128
sequence-level MLP input contribution = 2560
```

### 5.2 Add Same Support To Baseline Or Mark Out Of Scope

`enzymecage/baseline.py` has its own old mapping. Recommended:

```python
from .model import resolve_esm_dim
self.esm_dim = resolve_esm_dim(esm_model)
```

Baseline is not the current main route, but keeping it aligned prevents later
inference/baseline failures.

### 5.3 Add Early Dimension/Coverage Validation

Current dataset filters by UID coverage in `esm_node_feature.pt`, but does not
filter by sequence coverage in `seq2feature.pkl`.

Current missing sequence-level ESM behavior:

```text
print('ESM feature not found')
return torch.zeros(self.esm_dim)
```

For ESM-2 3B training, missing sequence-level features should be a hard error.

Recommended validation after dataset construction:

```text
dataset.esm_dim == model.esm_dim
all train/valid/test sequences exist in seq2feature.pkl
all seq2feature vectors have shape [model.esm_dim]
all pocket/node tensors have shape [N, model.esm_dim]
```

This prevents long training jobs from silently using zero ESM vectors.

### 5.4 Create New 3B Configs

Do not edit old ESM-C configs in place.

Create:

```text
config/train/pretrain_esm2_3b/seed_40.yaml
config/train/pretrain_esm2_3b/seed_41.yaml
config/train/pretrain_esm2_3b/seed_42.yaml
config/train/pretrain_esm2_3b/seed_43.yaml
config/train/pretrain_esm2_3b/seed_44.yaml
```

Each should set:

```yaml
esm_model: esm2_t36_3B_UR50D
esm_mean_feature: <FULL_EXPORT_ROOT>/feature/protein/ESM2_3B/protein_level/seq2feature.pkl
esm_node_feature: <FULL_EXPORT_ROOT>/feature/protein/ESM2_3B/pocket_node_feature/esm_node_feature.pt
pretrain_model: null
ckpt_dir: <NEW_3B_CHECKPOINT_DIR>
```

### 5.5 Do Not Load Old ESM-C Checkpoints

Old checkpoints contain 1152-d ESM-dependent layers and cannot load into a
2560-d model with strict `load_state_dict`.

For the first ESM-2 3B training:

```text
pretrain_model must remain null.
```

Partial checkpoint transfer is a separate research decision and should not be
mixed into the feature/model compatibility validation.

## 6. Expected Shape Changes

Current config has:

```yaml
use_esm: True
use_structure: True
use_drfp: True
use_prods_info: False
interaction_method: geo-enhanced-interaction
```

Old ESM-C:

```text
esm_dim = 1152
final MLP input dim = 1152 + 256 + 2048 = 3456
enzyme attention input dim = 1152 + 128 = 1280
```

New ESM-2 3B:

```text
esm_dim = 2560
final MLP input dim = 2560 + 256 + 2048 = 4864
enzyme attention input dim = 2560 + 128 = 2688
```

These shape increases are expected and are the reason old checkpoints are
incompatible.

## 7. Required Tiny Dry-Run After Patch

Before full training or full extraction, run a tiny dry-run:

```text
1. instantiate EnzymeCAGE with esm_model=esm2_t36_3B_UR50D;
2. verify model.esm_dim == 2560;
3. build a tiny GeometricDataset using the T1-G tiny ESM-2 3B feature artifacts;
4. load one DataLoader batch;
5. run model(batch) with no optimizer step;
6. require model output shape [batch_size];
7. intentionally misconfigure esm_model=ESM-C_600M with 2560-d features and
   verify the validator fails early.
```

Only after this dry-run passes should full ESM-2 3B extraction/training be
considered.

## 8. Teacher Decision Requested

Please approve one of:

```text
Option A: approve the minimal adaptation plan
  Add 3B dim support, early validation, new 3B configs, no old checkpoint load.

Option B: request a narrower patch
  Only EnzymeCAGE main model is adapted; Baseline/inference are explicitly out
  of scope for now.

Option C: request a different feature strategy
  Do not proceed to source patch until feature contract is changed.
```

Our recommendation is Option A.

## 9. Current Boundary

This report does not mean training is ready.

Current state:

```text
Feature-generation tiny audit: passed.
Source-code audit: found required changes.
Source-code patch: not yet applied.
Tiny loader/model dry-run: not yet run.
Full extraction/training: not approved.
```
