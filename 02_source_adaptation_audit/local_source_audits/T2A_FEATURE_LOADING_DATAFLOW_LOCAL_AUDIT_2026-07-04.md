# T2-A Feature Loading And Dataflow Local Audit

Date: 2026-07-04

## Scope

This is the first source-code audit for adapting EnzymeCAGE to the new ESM-2
3B feature assets.

Question answered here:

```text
Where do EnzymeCAGE training code and data loaders read ESM sequence-level and
pocket/node-level features, and where do those tensors enter model.forward()?
```

This report does not yet propose code changes. Dimension adaptation is T2-B.

## Verdict

```text
T2A_PASS_DATAFLOW_MAPPED_DIMENSION_AUDIT_REQUIRED_NEXT
```

The active training path is:

```text
train.py
  -> create_geometric_dataset(...)
  -> GeometricDataset
  -> EnzymeCAGE.forward(...)
```

The model consumes two distinct ESM-derived inputs:

```text
1. sequence-level ESM vector
   config key: esm_mean_feature
   file: protein_level/seq2feature.pkl
   lookup key in loader: protein sequence
   batch field: data.esm_feature
   model use: appended to all_features if use_esm=True

2. pocket/node-level ESM tensor
   config key: esm_node_feature
   file: pocket_node_feature/esm_node_feature.pt
   lookup key in loader: UID
   batch field: data['protein'].esm_node_feature
   model use: concatenated with GVP node output before enzyme attention
```

Both must be updated together for ESM-2 3B.

## Source Evidence

Line excerpts are stored in:

```text
../source_reference_manifests/T2A_SOURCE_LINE_EXCERPTS.txt
```

Key source files inspected:

```text
train.py
enzymecage/dataset/geometric.py
enzymecage/dataset/sharded_protein.py
enzymecage/model.py
config/train/pretrain/seed_42.yaml
config/train/pretrain/seed_40.yaml ... seed_44.yaml
```

## Training Entry

`train.py` builds the model and dataset from config:

```text
model = EnzymeCAGE(
    use_esm=model_conf.use_esm,
    use_structure=model_conf.use_structure,
    use_drfp=model_conf.use_drfp,
    use_prods_info=model_conf.use_prods_info,
    esm_model=model_conf.esm_model,
    ...
)
```

Then it calls:

```text
create_geometric_dataset(
    train_path=model_conf.train_path,
    valid_path=model_conf.valid_path,
    test_path=model_conf.test_path,
    protein_gvp_feat=model_conf.protein_gvp_feat,
    rxn_fp_path=model_conf.rxn_fp,
    mol_sdf_dir=model_conf.mol_conformation,
    esm_node_feature_path=model_conf.esm_node_feature,
    esm_mean_feature_path=model_conf.esm_mean_feature,
    reaction_center_path=model_conf.reaction_center,
    weight_col=weight_col,
)
```

Therefore the training config must point to both new ESM-2 3B files:

```text
esm_mean_feature: .../feature/protein/ESM2_3B/protein_level/seq2feature.pkl
esm_node_feature: .../feature/protein/ESM2_3B/pocket_node_feature/esm_node_feature.pt
```

## Dataset Loading

`create_geometric_dataset()` loads:

```text
protein_dict = load_protein_gvp_data(protein_gvp_feat)
esm_node_feature = load_pocket_node_feature_data(esm_node_feature_path)
```

Then each split goes through `load_geometric_dataset()`, which filters rows by:

```text
intersect_proteins = set(protein_gvp_feat.keys()) & proteins & set(esm_node_feature.keys())
```

Important:

```text
The split filtering uses UID coverage in pocket/node ESM features.
It does not filter by seq2feature.pkl coverage.
```

If a sequence-level ESM vector is missing, `GeometricDataset.get_esm_feat()`
falls back to zeros of `self.esm_dim`.

This means the full-run audit must explicitly verify `seq2feature.pkl` covers
all sequences in train/valid/test, not only that `esm_node_feature.pt` covers
all UIDs.

## Sequence-Level ESM Input

In `GeometricDataset.__init__()`:

```text
self.esm_feat_dict = pkl.load(open(esm_feature_path, 'rb')) if esm_feature_path else None
```

In `GeometricDataset.get()`:

```text
data.esm_feature = self.get_esm_feat(idx)
```

In `GeometricDataset.get_esm_feat()`:

```text
if self.esm_feat_dict and self.seqs[idx] in self.esm_feat_dict:
    return torch.tensor(self.esm_feat_dict[self.seqs[idx]], dtype=torch.float)
else:
    print('ESM feature not found')
    return torch.zeros(self.esm_dim)
```

This confirms the sequence-level asset must remain keyed by full protein
sequence, matching the first feature audit.

## Pocket/Node-Level ESM Input

In `GeometricDataset.__init__()`:

```text
self.pocket_node_feature = load_pocket_node_feature_data(pocket_node_feature)
first_uid = next(iter(self.pocket_node_feature.keys()))
self.esm_dim = self.pocket_node_feature[first_uid].shape[1]
```

In `GeometricDataset.get()`:

```text
data['protein'].esm_node_feature = torch.as_tensor(
    self.pocket_node_feature[uniprot_id], dtype=torch.float
)
```

Then it enforces node-count alignment:

```text
n_nodes_esm = len(data['protein'].esm_node_feature)
n_nodes_gvp = len(protein_node_xyz)
assert n_nodes_esm == n_nodes_gvp
```

This is compatible with the first audit's feature contract only if the new
ESM-2 3B pocket tensor has the same node count as the GVP pocket tensor for
every UID.

The T1-G2 tiny audit confirmed this for 5 UIDs.

## Model Consumption

In `EnzymeCAGE.forward()` the pocket/node ESM tensor is used here:

```text
gvp_output = self.gvp_encoder(...)
esm_output = data['protein'].esm_node_feature
enzyme_output = torch.cat([gvp_output, esm_output], dim=-1)
enzyme_out_batched, enzyme_out_mask = to_dense_batch(enzyme_output, enzyme_batch)
```

This concatenated node representation then enters:

```text
self.enzyme_attention(...)
self.interaction_model(...)
```

The sequence-level ESM vector is used separately:

```text
esm_embedding, _ = to_dense_batch(data.esm_feature, data.esm_feature_batch)
all_features.append(esm_embedding)
```

Then all feature groups are concatenated:

```text
all_features = torch.cat(all_features, dim=-1)
output = self.mlp(all_features).squeeze(-1)
```

Therefore both ESM branches affect model dimensions:

```text
1. pocket/node ESM dimension affects enzyme node attention input;
2. sequence-level ESM dimension affects the final MLP input dimension.
```

## Sharded Feature Support

`enzymecage/dataset/sharded_protein.py` supports sharded pocket ESM features:

```text
load_pocket_node_feature_data(path)
  -> _load_sharded_mapping(path, expected_format="sharded_esm_pocket_v1")
```

It also supports non-sharded dictionaries.

This matters for full ESM-2 3B because a full `esm_node_feature.pt` may be
large. The current loader can already consume the prior sharded manifest
format if the full-run export uses it.

## Current Config Evidence

The current seed configs use old ESM-C paths:

```text
esm_model: ESM-C_600M
esm_mean_feature: dataset/RHEA/2025-02-05/feature/protein/ESM-C_600M/protein_level/seq2feature.pkl
esm_node_feature: dataset/RHEA/2025-02-05/feature/protein/ESM-C_600M/pocket_node_feature/esm_node_feature.pt
```

These must not be reused unchanged for ESM-2 3B.

## Risks Identified For Next Audit

T2-A identifies these risks to audit in T2-B:

```text
1. EnzymeCAGE.__init__ only recognizes ESM-C_600M and esm2_t33_650M_UR50D.
   It does not recognize ESM2_3B / esm2_t36_3B_UR50D.

2. model.esm_dim is currently set by esm_model name:
   ESM-C_600M -> 1152
   esm2_t33_650M_UR50D or None -> 1280
   unknown -> ValueError

3. Dataset self.esm_dim is inferred from pocket_node_feature.shape[1], but the
   model independently sets self.esm_dim from config. These can diverge.

4. Missing seq2feature vectors silently become zeros of dataset-inferred
   self.esm_dim, so coverage checks must be explicit.

5. Baseline/GVP legacy dataset code contains separate ESM dimension assumptions
   and may need either exclusion or adaptation depending on the training path.
```

## T2-A Decision

T2-A is complete:

```text
Feature loading and dataflow are mapped.
Proceed to T2-B: ESM dimension hard-code and model-shape audit.
```
