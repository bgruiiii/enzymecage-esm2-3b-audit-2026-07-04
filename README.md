# EnzymeCAGE ESM-2 3B Audit Package

Date: 2026-07-04

## Purpose

This repository is a teacher-review package for the planned replacement of the
old EnzymeCAGE ESM-C/600M feature assets with newly generated ESM-2 3B feature
assets.

It answers two questions:

```text
1. Can ESM-2 3B generate EnzymeCAGE-compatible feature files?
2. What EnzymeCAGE source-code changes are required before those 2560-d
   features can be used in training?
```

## Executive Status

```text
Feature-generation tiny audit: PASSED
Source-code readiness audit: SOURCE CHANGES REQUIRED
Full extraction: NOT APPROVED YET
Training: NOT APPROVED YET
```

The current recommendation is:

```text
Use ESM-2 3B with model name esm2_t36_3B_UR50D, layer 36, dim 2560.
Preserve the old EnzymeCAGE ESM-C feature contract by using untrimmed L+2
token coordinates.
Patch EnzymeCAGE source code to support 2560-d ESM features.
Run a tiny loader/model forward dry-run before full extraction or training.
```

## Directory Guide

```text
01_feature_generation_audit/
  Teacher-facing report and evidence for ESM-2 3B feature generation.
  This covers the L vs L+2 coordinate issue, pocket-node extraction, BOS/CLS
  token inclusion, and the 5-UID tiny final-contract audit.

02_source_adaptation_audit/
  Teacher-facing source-code audit for EnzymeCAGE training compatibility.
  This maps how ESM features enter the loader/model and explains why current
  code must be patched for dim 1152 -> 2560.

03_training_source_code_snapshot/
  Compact snapshot of the current unmodified training-related source code.
  This lets reviewers inspect the exact loader/model/config code that the
  source audit refers to.
```

## Main Reports

Read these first:

```text
01_feature_generation_audit/TEACHER_ESM3B_FEATURE_GENERATION_AUDIT_REPORT_2026-07-04.md
02_source_adaptation_audit/TEACHER_ENZYMECAGE_SOURCE_ADAPTATION_AUDIT_REPORT_2026-07-04.md
03_training_source_code_snapshot/README.md
```

## Feature Contract Proposed For Teacher Review

If strict compatibility with the old accepted EnzymeCAGE ESM-C/600M assets is
approved, the ESM-2 3B full-run export should generate:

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

Important caveat:

```text
The old-compatible pocket indices selected exactly one BOS/CLS token in each of
the 5 audited proteins. This appears to be part of the old accepted EnzymeCAGE
ESM-C/600M feature contract. It is not a biological claim that BOS/CLS is a
real pocket residue.
```

## Source-Code Change Proposed For Teacher Review

Current code supports:

```text
ESM-C_600M -> 1152
esm2_t33_650M_UR50D -> 1280
```

It does not support:

```text
esm2_t36_3B_UR50D -> 2560
```

Minimum proposed adaptation:

```text
1. Add ESM-2 3B dim support: esm2_t36_3B_UR50D -> 2560.
2. Add early feature-dimension and coverage validation.
3. Create new 3B training configs instead of modifying old ESM-C configs.
4. Keep pretrain_model: null for the first 3B run.
5. Run a tiny loader/model forward dry-run before full training.
```

## What This Package Does Not Contain

This repository intentionally does not include large feature binaries:

```text
*.npz full node matrices
*.pt ESM pocket tensors
full ESM-2 3B extraction outputs
model checkpoints
```

The package contains compact reports, local review notes, HPC returned
summaries, JSON/CSV evidence, and file manifests.

## Teacher Decision Requested

Please review:

```text
1. Whether to approve strict old-feature compatibility, including BOS/CLS in
   pocket tensors where old-compatible indices select it.
2. Whether to approve the minimal source-code adaptation plan for 2560-d ESM-2
   3B features.
3. Whether to proceed to source patch + tiny loader/model dry-run.
```

Full extraction and training should start only after those approvals and the
tiny dry-run pass.
