# P0 ESM-3B T1-G Tiny Final-Contract Export

status = T1G_BLOCKED
host = f13r4n00
selected_uid_count = 5
model = esm2_t36_3B_UR50D
repr_layer = 36
final_root = /public/home/acfbwjsi7s/enzymecage_lucapcycle_adapter_data_2026-06-30/p0_esm3b_feature_regen_audits_20260703/t1g_tiny_final_contract_export/outputs/feature/protein/ESM2_3B

## Per-UID Results

- P20903 status=PASS node=[22, 2560] protein=[2560] pocket=[4, 2560] BOS=1 EOS=0 residues=3 node_vs_t1e=3.814697265625e-06 pocket_vs_t1e=9.5367431640625e-07
- Q7NL66 status=PASS node=[246, 2560] protein=[2560] pocket=[34, 2560] BOS=1 EOS=0 residues=33 node_vs_t1e=7.212162017822266e-06 pocket_vs_t1e=4.76837158203125e-06
- B8GXA8 status=PASS node=[333, 2560] protein=[2560] pocket=[33, 2560] BOS=1 EOS=0 residues=32 node_vs_t1e=0.0 pocket_vs_t1e=0.0
- Q5FRT2 status=FAIL node=None protein=None pocket=None BOS=None EOS=None residues=None node_vs_t1e=None pocket_vs_t1e=None
- Q6CPV1 status=PASS node=[1002, 2560] protein=[2560] pocket=[23, 2560] BOS=1 EOS=0 residues=22 node_vs_t1e=0.0 pocket_vs_t1e=0.0

## Blockers

- uid_failed:Q5FRT2
