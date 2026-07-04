# T2-C Proposed Source Adaptation Plan

Date: 2026-07-04

## Scope

This plan proposes the minimal EnzymeCAGE source/config changes required to
consume the audited ESM-2 3B feature contract.

No source code has been changed in this step.

## Target Feature Contract

Approved by tiny feature audit T1-G2:

```text
ESM model: esm2_t36_3B_UR50D
ESM dim: 2560

seq2feature.pkl
  key = protein sequence
  value shape = [2560]

esm_node_feature.pt
  key = UID
  value shape = [N_pocket,2560]
```

## Proposed Change Summary

Required code/config changes:

```text
1. Add ESM-2 3B dimension support to EnzymeCAGE model construction.
2. Add the same dimension support to Baseline or explicitly keep Baseline out
   of scope.
3. Add early feature-dimension validation before training starts.
4. Create new 3B training config files instead of modifying old ESM-C configs.
5. Keep old checkpoints disabled for 3B unless partial-loading is intentionally
   implemented later.
```

Recommendation:

```text
Implement 1, 2, 3, 4.
Do not implement partial checkpoint loading in this phase.
```

## Change 1: Add Shared ESM Dimension Resolver

Recommended location:

```text
enzymecage/model.py
```

Add a small resolver near imports or before `EnzymeCAGE`:

```python
ESM_MODEL_DIMS = {
    "ESM-C_600M": 1152,
    "esm2_t33_650M_UR50D": 1280,
    "esm2_t36_3B_UR50D": 2560,
    "ESM2_3B": 2560,
}


def resolve_esm_dim(esm_model):
    if not esm_model:
        return ESM_MODEL_DIMS["esm2_t33_650M_UR50D"]
    if esm_model not in ESM_MODEL_DIMS:
        raise ValueError(
            f"Invalid ESM model name: {esm_model}. "
            f"Known values: {sorted(ESM_MODEL_DIMS)}"
        )
    return ESM_MODEL_DIMS[esm_model]
```

Then replace:

```python
if esm_model == 'ESM-C_600M':
    self.esm_dim = 1152
elif esm_model == 'esm2_t33_650M_UR50D' or not esm_model:
    self.esm_dim = 1280
else:
    raise ValueError('Invalid ESM model name')
```

with:

```python
self.esm_dim = resolve_esm_dim(esm_model)
```

Why:

```text
This guarantees the model builds all dependent Linear/Attention/MLP dimensions
with 2560 when config says esm2_t36_3B_UR50D.
```

## Change 2: Use Same Resolver In Baseline

Recommended location:

```text
enzymecage/baseline.py
```

Import:

```python
from .model import resolve_esm_dim
```

Then replace Baseline's local dimension if/elif with:

```python
self.esm_dim = resolve_esm_dim(esm_model)
```

Why:

```text
Baseline is not the current training target, but it shares the same `esm_model`
config convention. Keeping it aligned prevents later inference/baseline tests
from failing on the same 3B model string.
```

If teacher wants an even narrower patch:

```text
Baseline may be declared out of scope, but then configs using `model: baseline`
must not be used for 3B.
```

## Change 3: Add Early Feature Dimension Validation

Recommended location:

```text
train.py
```

After dataset creation and before training, add explicit checks:

```python
def validate_esm_dimensions(model, datasets):
    expected_dim = model.esm_dim
    for split_name, dataset in datasets:
        if hasattr(dataset, "esm_dim") and dataset.esm_dim != expected_dim:
            raise ValueError(
                f"{split_name} pocket ESM dim mismatch: "
                f"dataset.esm_dim={dataset.esm_dim}, model.esm_dim={expected_dim}"
            )
        if getattr(dataset, "esm_feat_dict", None):
            bad = []
            for seq in set(dataset.seqs):
                if seq not in dataset.esm_feat_dict:
                    bad.append(("missing", seq[:30], None))
                else:
                    shape = tuple(dataset.esm_feat_dict[seq].shape)
                    if shape != (expected_dim,):
                        bad.append(("bad_shape", seq[:30], shape))
                if len(bad) >= 5:
                    break
            if bad:
                raise ValueError(
                    f"{split_name} seq2feature ESM dim/coverage failed: {bad}"
                )
```

Then call:

```python
validate_esm_dimensions(
    model,
    [("train", train_set), ("valid", valid_set), ("test", test_set)],
)
```

Why:

```text
The current loader filters by UID coverage in esm_node_feature.pt, but it does
not filter by seq2feature.pkl coverage. Missing seq2feature currently becomes
zeros, which would hide extraction/coverage errors.
```

Important design choice:

```text
For the 3B full run, missing sequence-level ESM features should be a hard error,
not silent zero fallback.
```

## Change 4: Optional Dataset-Level Strict Mode

Alternative or supplement to Change 3:

```text
Add strict validation in GeometricDataset.__init__.
```

But this would change dataset behavior globally. The safer first patch is to
validate in `train.py` after dataset construction, because:

```text
1. It is explicit to the training path.
2. It avoids changing old inference/demo behavior until we intentionally update it.
3. It gives a clear error before long training begins.
```

For `infer.py`, add the same validator before loading checkpoints if inference
will be used with 3B.

## Change 5: Create New 3B Configs

Do not edit the old seed configs in place.

Create new configs, for example:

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

Why:

```text
Keeping old ESM-C configs unchanged preserves reproducibility and prevents
accidental use of 3B paths with old checkpoint directories.
```

## Change 6: Do Not Load Old Checkpoints

Current code uses:

```python
model.load_state_dict(pretrain_model)
```

This requires exact tensor shape matches. Old ESM-C checkpoints contain 1152-d
ESM-dependent layers and are not compatible with 2560-d layers.

For the first 3B training run:

```text
pretrain_model must remain null.
```

Partial checkpoint transfer could be designed later, but should not be mixed
with first 3B feature validation.

## Expected Shape Changes In EnzymeCAGE

For current training settings:

```yaml
use_esm: True
use_structure: True
use_drfp: True
use_prods_info: False
interaction_method: geo-enhanced-interaction
```

Old ESM-C model:

```text
esm_dim = 1152
final MLP input dim = 1152 + 256 + 2048 = 3456
enzyme attention input dim = 1152 + 128 = 1280
```

New ESM-2 3B model:

```text
esm_dim = 2560
final MLP input dim = 2560 + 256 + 2048 = 4864
enzyme attention input dim = 2560 + 128 = 2688
```

These changes are expected. They mean old checkpoints cannot be loaded, but
new training from scratch can build correctly if `self.esm_dim=2560`.

## Required Dry-Run After Code Patch

Before full training:

```text
1. instantiate EnzymeCAGE with esm_model=esm2_t36_3B_UR50D;
2. verify model.esm_dim == 2560;
3. build a tiny GeometricDataset using the T1-G tiny 3B features;
4. load one DataLoader batch;
5. run model(batch) with no optimizer step;
6. require output shape [batch_size] and no dimension error;
7. verify validator fails intentionally if esm_model is set to ESM-C_600M while
   features are 2560-d.
```

This dry-run should be a separate audit step before full training.

## Proposed Minimal Patch Files

Expected files to edit:

```text
enzymecage/model.py
enzymecage/baseline.py
train.py
infer.py  # only if inference will be used before/with 3B checkpoints
config/train/pretrain_esm2_3b/*.yaml
```

Expected files not to edit in this phase:

```text
feature/main.py
enzymecage/dataset/sharded_protein.py
enzymecage/attention.py
enzymecage/interaction.py
enzymecage/schnet.py
```

Reason:

```text
Feature generation is already handled by the new audited 3B extraction flow.
The attention/interactions already accept dynamic input_dim from model.esm_dim.
```

## Teacher Review Decision

Recommended decision:

```text
Approve this minimal adaptation plan, then implement source changes and run a
tiny loader/model forward dry-run before full ESM-2 3B extraction or training.
```

Do not proceed directly to full training from the feature audit alone.
