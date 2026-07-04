# P0 ESM-3B T1-A Code Audit

status = T1A_BLOCKED
timestamp = 2026-07-03T16:17:01

## Boundary

No model load, no inference, no download, no feature generation, no training.

## Key Decision

Use EnzymeCAGE's feature storage/pocket-extraction architecture and only reuse
ESM-2 3B raw per-residue extraction logic from Luca/fair-esm.
Do not use Luca pooling outputs.

## Expected Contract

- raw node matrix: `node_feature` shape `[L, 2560]`
- sequence mean: shape `[2560]`, keyed by sequence
- pocket node: shape `[N_pocket, 2560]`, keyed by UniprotID

## Key Findings

- ESM-2 3B model weights cached: **True** (0.0 MB)
- ESM-2 3B contact regression model: **True**
- fair-esm pip installed: **False**
- torch ROCm login-node issue: **False** (will work on compute node)
- EnzymeCAGE has ESM-2 650M branch: **True**
- EnzymeCAGE has ESM-C 600M branch: **True**
- EnzymeCAGE missing ESM-2 3B branch: **True** (needs T2 adaptation)
- Luca has 3B loader code: **True**
- Luca special-token trimming logic: **True**

## Blockers

- fair_esm_package_not_pip_installed

## Warnings

- none

## Inspected Files

- exists=True path=`/public/home/acfbwjsi7s/EnzymeCAGE-master/feature/main.py`
- exists=False path=`/public/home/acfbwjsi7s/EnzymeCAGE-master/feature/fix_pocket_esm_mismatch.py`
- exists=True path=`/public/home/acfbwjsi7s/EnzymeCAGE-master/enzymecage/model.py`
- exists=True path=`/public/home/acfbwjsi7s/EnzymeCAGE-master/enzymecage/dataset/geometric.py`
- exists=True path=`/public/home/acfbwjsi7s/LucaPCycle-3/LucaPCycle-3/src/llm/esm/predict_embedding.py`
- exists=True path=`/public/home/acfbwjsi7s/LucaPCycle-3/LucaPCycle-3/src/encoder.py`
- exists=True path=`/public/home/acfbwjsi7s/LucaPCycle-3/LucaPCycle-3/src/lucaprot/models/lucaprot.py`
- exists=True path=`/public/home/acfbwjsi7s/lucapcycle_seq_matrix_m1_m2_official_2026-06-26/features/gateF3_full195743_embeddings_20260628_195812/scripts/export_feature_shard.py`

## Python Env Summary

- python=`/public/home/acfbwjsi7s/envs/lucapcycle_m2/bin/python` has_esm2_t36_3B_UR50D=None
- python=`/usr/bin/python` has_esm2_t36_3B_UR50D=None

## Model Cache

- esm2_t36_3B_UR50D-contact-regression.pt: 0.0 MB
- esm2_t36_3B_UR50D.pt: 5.29 GB

## Return Files

- P0_ESM3B_T1A_CODE_AUDIT.md
- p0_esm3b_t1a_code_audit.json
- source_file_line_references.csv
- inspected_paths.txt
- run.log
