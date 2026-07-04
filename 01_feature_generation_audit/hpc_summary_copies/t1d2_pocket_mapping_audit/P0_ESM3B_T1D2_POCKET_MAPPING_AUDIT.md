# P0 ESM-3B T1-D2 Pocket Mapping Audit

status = T1D2_BLOCKED_MAPPING_NOT_PROVEN
host = login04
selected_uid_count = 5

## Per-UID Results

- P20903 status=BLOCKED_REFERENCE_MAPPING_UNRESOLVED pocket_only=False current_prefix=False current_equals_reference=False current_match=0.0 legacy_match=0.5
- Q7NL66 status=BLOCKED_REFERENCE_MAPPING_UNRESOLVED pocket_only=False current_prefix=False current_equals_reference=False current_match=0.029411764705882353 legacy_match=0.058823529411764705
- B8GXA8 status=BLOCKED_REFERENCE_MAPPING_UNRESOLVED pocket_only=False current_prefix=False current_equals_reference=False current_match=0.12121212121212122 legacy_match=0.12121212121212122
- Q5FRT2 status=BLOCKED_CURRENT_MAPPING_SUSPICIOUS pocket_only=True current_prefix=True current_equals_reference=False current_match=0.05263157894736842 legacy_match=1.0
- Q6CPV1 status=BLOCKED_CURRENT_MAPPING_SUSPICIOUS pocket_only=True current_prefix=True current_equals_reference=False current_match=0.08695652173913043 legacy_match=1.0

## Blockers

- uid_reference_unresolved:P20903
- uid_reference_unresolved:Q7NL66
- uid_reference_unresolved:B8GXA8
- uid_mapping_suspicious:Q5FRT2
- uid_mapping_suspicious:Q6CPV1

## Interpretation Rule

- If status is T1D2_PASS_CURRENT_MAPPING_ACCEPTABLE, local review may accept T1-D.
- If status is T1D2_BLOCKED_MAPPING_NOT_PROVEN, do not use T1-D output; redo pocket extraction with corrected mapping.
