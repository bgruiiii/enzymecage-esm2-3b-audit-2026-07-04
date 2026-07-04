# T2-B ESM Dimension Hard-Code Local Audit

Date: 2026-07-04

## Scope

This audit answers:

```text
Where does EnzymeCAGE assume old ESM dimensions, and what will break if we
point the training config to ESM-2 3B features with dim=2560?
```

This is still read-only. No source code has been changed.

## Verdict

```text
T2B_BLOCKED_SOURCE_CHANGES_REQUIRED_BEFORE_3B_TRAINING
```

Current EnzymeCAGE training code cannot safely consume ESM-2 3B features by
config-only changes.

Main reason:

```text
EnzymeCAGE.__init__ only maps:
  ESM-C_600M -> 1152
  esm2_t33_650M_UR50D or None -> 1280

It does not support:
  esm2_t36_3B_UR50D / ESM2_3B -> 2560
```

If we set `esm_model: esm2_t36_3B_UR50D`, the model raises `ValueError`.
If we lie and keep `esm_model: ESM-C_600M`, the model builds 1152-d layers and
will fail when it receives 2560-d tensors.

## Source Evidence

Line excerpts are stored in:

```text
../source_reference_manifests/T2B_DIMENSION_SOURCE_LINE_EXCERPTS.txt
```

## Hard Blocker 1: Main Model Does Not Recognize ESM-2 3B

In `enzymecage/model.py`, `EnzymeCAGE.__init__` sets:

```python
if esm_model == 'ESM-C_600M':
    self.esm_dim = 1152
elif esm_model == 'esm2_t33_650M_UR50D' or not esm_model:
    self.esm_dim = 1280
else:
    raise ValueError('Invalid ESM model name')
```

Therefore `esm_model: esm2_t36_3B_UR50D` or `esm_model: ESM2_3B` currently
cannot instantiate the model.

## Hard Blocker 2: Main Model Builds Multiple Layers From `self.esm_dim`

`self.esm_dim` controls at least three model-shape surfaces:

```python
in_feat_dim += self.esm_dim
self.enzyme_transform_layer = nn.Linear(self.esm_dim + self.embed_dim, self.embed_dim)
enz_node_dim = self.esm_dim + self.embed_dim
self.enzyme_attention = MultiHeadAttention(..., input_dim=enz_node_dim)
```

The sequence-level ESM vector enters final MLP input size:

```python
esm_embedding, _ = to_dense_batch(data.esm_feature, data.esm_feature_batch)
all_features.append(esm_embedding)
all_features = torch.cat(all_features, dim=-1)
output = self.mlp(all_features)
```

The pocket/node ESM tensor enters enzyme node attention:

```python
esm_output = data['protein'].esm_node_feature
enzyme_output = torch.cat([gvp_output, esm_output], dim=-1)
```

With ESM-2 3B, both of these ESM tensors are 2560-d. The model must build all
dependent layers with `self.esm_dim = 2560`.

## Hard Blocker 3: Configs Still Point To ESM-C

Current training seed configs use:

```yaml
esm_model: ESM-C_600M
esm_mean_feature: dataset/RHEA/2025-02-05/feature/protein/ESM-C_600M/protein_level/seq2feature.pkl
esm_node_feature: dataset/RHEA/2025-02-05/feature/protein/ESM-C_600M/pocket_node_feature/esm_node_feature.pt
```

These paths and `esm_model` name must be changed for a 3B run.

Required target values should be explicit, for example:

```yaml
esm_model: esm2_t36_3B_UR50D
esm_mean_feature: .../feature/protein/ESM2_3B/protein_level/seq2feature.pkl
esm_node_feature: .../feature/protein/ESM2_3B/pocket_node_feature/esm_node_feature.pt
```

The exact paths should point to the full-run exported assets after teacher
approval.

## Hard Blocker 4: Inference Has The Same Model-Dim Problem

`infer.py` instantiates `EnzymeCAGE` using the same `esm_model` config field.

Therefore any inference/external-test/case-study config using ESM-2 3B will
need the same model-dimension support as training.

This does not block training-only code changes, but it should be included in
the final adaptation plan so later inference does not fail.

## Baseline Branch

`enzymecage/baseline.py` has its own dimension mapping:

```python
if esm_model == 'ESM-C_600M':
    self.esm_dim = 1152
elif esm_model == 'esm2_t33_650M_UR50D' or not esm_model:
    self.esm_dim = 1280
```

It does not raise on unknown values, but if `esm_model` is unknown then
`self.esm_dim` may not be set before:

```python
hidden_dims[0] = self.esm_dim + 2048
```

This branch is not used by the current EnzymeCAGE training plan, but it is a
nearby source risk. We should either:

```text
1. explicitly mark baseline as out of scope for the 3B training run; or
2. update the same ESM dim resolver for Baseline too.
```

Recommendation: update both `EnzymeCAGE` and `Baseline` through one shared or
consistent dimension mapping to avoid future inconsistency.

## Dataset Dimension Behavior

`GeometricDataset` infers a fallback dimension from the pocket-node file:

```python
first_uid = next(iter(self.pocket_node_feature.keys()))
self.esm_dim = self.pocket_node_feature[first_uid].shape[1]
```

Then missing sequence-level ESM feature falls back to:

```python
return torch.zeros(self.esm_dim)
```

For ESM-2 3B, this fallback would be 2560 if the pocket file is 2560-d.

Risk:

```text
The dataset and model determine ESM dimension separately.
Dataset infers from feature file.
Model infers from `esm_model` string.
If these disagree, the failure may happen later in forward(), not at load time.
```

The adaptation should add an explicit early assertion:

```text
dataset.esm_dim == model.esm_dim
```

or validate both sequence and pocket feature dimensions before training.

## Legacy GVP Dataset Branch

`enzymecage/gvp/gvp_dataset.py` contains old fallback constants:

```python
return torch.zeros(1280)
```

This branch is not used by current `train.py`, which calls
`create_geometric_dataset`, but it is still source code that can silently
produce wrong fallback dimensions if used elsewhere.

Recommendation:

```text
Do not include legacy gvp_dataset.py in the first 3B training path unless it is
also adapted and tested.
```

## Pretrained Checkpoint Risk

`train.py` loads `pretrain_model` with:

```python
model.load_state_dict(pretrain_model)
```

A checkpoint trained with old ESM-C/600M dimensions will not be compatible with
new 2560-d ESM layers.

Current pretrain configs show:

```yaml
pretrain_model: null
```

For a 3B first run, this should remain null unless we implement intentional
partial checkpoint loading. Do not load old 1152-d checkpoints into the 2560-d
model.

## T2-B Required Source Changes

At minimum, before 3B training:

```text
1. Add ESM-2 3B as a recognized model/dim option:
   esm2_t36_3B_UR50D -> 2560
   optionally alias ESM2_3B -> 2560

2. Ensure EnzymeCAGE layers are built with `esm_dim=2560`.

3. Update/create training configs to use:
   esm_model: esm2_t36_3B_UR50D
   ESM2_3B feature paths
   pretrain_model: null

4. Add an early dimension validation so mismatched config/features fail before
   long training starts.

5. Decide whether Baseline should be adapted now or explicitly out of scope.
```

## T2-B Decision

T2-B is complete:

```text
Source changes are required.
Proceed to T2-C: propose exact minimal code/config adaptation and validation
tests before touching training.
```
