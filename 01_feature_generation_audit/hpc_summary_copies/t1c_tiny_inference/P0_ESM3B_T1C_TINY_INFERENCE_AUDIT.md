# P0 ESM-3B T1-C Tiny Inference Audit

status = T1C_PASS_PENDING_LOCAL_REVIEW
host = f13r4n00
model_name = esm2_t36_3B_UR50D
repr_layer = 36
expected_dim = 2560
unique_uid_count = 107706
safe_uid_count_len_le_1022 = 107706
too_long_uid_count_len_gt_1022 = 0

## Selected UIDs

- P20903 length=20
- Q7NL66 length=244
- B8GXA8 length=331
- Q5FRT2 length=427
- Q6CPV1 length=1000

## Per-UID Results

- P20903 status=PASS len=20 node_shape=[20, 2560] seconds=14.845
- Q7NL66 status=PASS len=244 node_shape=[244, 2560] seconds=0.466
- B8GXA8 status=PASS len=331 node_shape=[331, 2560] seconds=0.571
- Q5FRT2 status=PASS len=427 node_shape=[427, 2560] seconds=0.778
- Q6CPV1 status=PASS len=1000 node_shape=[1000, 2560] seconds=1.809

## Blockers

- none
