# Training Source Code Snapshot

Date: 2026-07-04

## Purpose

This directory contains a compact snapshot of the current EnzymeCAGE training
source code relevant to ESM feature loading and model dimension adaptation.

Important:

```text
This is the current unmodified source snapshot used for audit.
It is not the patched ESM-2 3B version.
```

The proposed source adaptation is described in:

```text
../02_source_adaptation_audit/TEACHER_ENZYMECAGE_SOURCE_ADAPTATION_AUDIT_REPORT_2026-07-04.md
../02_source_adaptation_audit/local_source_audits/T2C_PROPOSED_SOURCE_ADAPTATION_PLAN_2026-07-04.md
```

## Directory Contents

```text
root_files/
  train.py      Main training entry.
  infer.py      Inference entry; has the same esm_model dimension issue.
  config.py     YAML config loader.
  utils.py      File checks and utility functions.

enzymecage/
  model.py      Main EnzymeCAGE model. Current hard-coded ESM dims are here.
  baseline.py   Baseline model. Has a separate old ESM dim mapping.
  base.py       Evaluation utilities and shared column names.
  attention.py  Multi-head attention used by the main model.
  interaction.py Cross-attention module used by EnzymeCAGE.
  schnet.py     Molecule encoder dependency.

enzymecage/dataset/
  geometric.py        Main dataset used by train.py.
  baseline.py         Baseline dataset.
  sharded_protein.py  Loader for sharded GVP and sharded ESM pocket features.
  __init__.py

enzymecage/gvp/
  Minimal GVP dependency files required by model.py imports.

config_examples/
  train_pretrain/ Current old ESM-C training seed configs.
  infer/          Current old ESM-C inference config examples.
```

## Teacher Review Focus

The most important files for the ESM-2 3B adaptation are:

```text
enzymecage/model.py
  Current EnzymeCAGE.__init__ only maps:
    ESM-C_600M -> 1152
    esm2_t33_650M_UR50D -> 1280
  It does not support esm2_t36_3B_UR50D -> 2560.

enzymecage/dataset/geometric.py
  Loads:
    esm_mean_feature / seq2feature.pkl by protein sequence.
    esm_node_feature.pt by UID.
  Sends:
    data.esm_feature to the final MLP branch.
    data['protein'].esm_node_feature to the pocket/node attention branch.

root_files/train.py
  Passes esm_model and feature paths from YAML config into model/dataset.
  Should run early dimension validation after dataset construction.

root_files/infer.py
  Uses the same model construction path for inference.
  It will need matching ESM-2 3B support if inference is run with 3B features.

config_examples/train_pretrain/*.yaml
  Current configs point to old ESM-C_600M features and must not be reused
  unchanged for ESM-2 3B training.
```

## Proposed Patch Summary

The proposed minimal patch is:

```text
1. Add a shared ESM dimension resolver:
   ESM-C_600M -> 1152
   esm2_t33_650M_UR50D -> 1280
   esm2_t36_3B_UR50D -> 2560
   ESM2_3B -> 2560

2. Use that resolver in EnzymeCAGE and Baseline.

3. Add early train/infer validation:
   model.esm_dim must match loaded pocket-node feature dim.
   all seq2feature vectors must exist and have shape [model.esm_dim].

4. Create separate ESM-2 3B configs.

5. Keep pretrain_model: null for the first 3B run.
```

No full extraction or training should start before this patch and the tiny
loader/model dry-run pass.
