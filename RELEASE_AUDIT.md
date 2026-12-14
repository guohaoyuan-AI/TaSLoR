# TaSLoR lean public release audit — Final v1

Date: 2026-12-14

**Technical release status: PASS**

| Item | Evidence | Status |
|---|---|---|
| Upstream repository | `ultralytics/ultralytics` | VERIFIED |
| Upstream commit | `e24cfa86e70fd288f5800fec746b038679220c72` | VERIFIED |
| Ultralytics version | `8.4.102` | VERIFIED |
| Pristine `loss.py` | official commit + recovered clean source | SHA256 `955c7ea94499ece609d641246bef7355cad2619d0b7aee4016ffd466ca1034cc` |
| Actual frozen TaSLoR `loss.py` | recovered experimental source | SHA256 `d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144` |
| `tal.py` | official commit + actual/clean source | unchanged, SHA256 `67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc` |
| Frozen patch | original release artifact + recovered evidence | SHA256 `aa976abb395a23df9e6d9d2e050e8753af567894958fa858b347dee08056d1d7` |
| Patch reconstruction | applied to recovered pristine `loss.py` | PASS; byte-identical to actual frozen `loss.py` |
| Formal seed42 args | recovered original `args.yaml` | SHA256 `05f833b9e75d45fb996324f15a034a1d78774ac80f0efe37808f29b0f7b55dc5` |
| Formal seed43 args | recovered original `args.yaml` | SHA256 `b88cdd0145b1724306b41f8a159dfb6392dfbbdc75c0a060185038b01da15af2` |
| Formal seed44 args | recovered original `args.yaml` | SHA256 `33fee91c4596097c6da63f3cafdd63b01b925236a01fe26af86bf992e3412578` |
| Public training protocol | sanitized projection of three original args files | VERIFIED |
| Minimal training entrypoint | `scripts/train_taslor.py` | syntax verified; checks runtime source identity before training |
| Frozen evaluator | `evaluation/group_ap_evaluator.py` | syntax verified; original SHA retained |
| Private path / email scan | whole final tree | PASS |
| Images/labels/checkpoints | whole final tree | none included |
| New model training/inference/evaluation | release preparation | NOT RUN |
| Historical P17 Code S1 helper/tests | not recovered | explicitly excluded; no fabricated substitute |

## Verification boundary

The finalization process performed source/hash checks, patch reconstruction, Python syntax checks, CLI help smoke checks, archive-integrity checks, and privacy scans only. It did not train a model, run inference, rerun evaluation, or access a new Test split.

The release is technically self-contained for applying the frozen TaSLoR modification to the verified upstream source and starting training with user-supplied lawful data/weights. Reproducing the paper's Wildlife5 numbers additionally requires the restricted dataset and original run assets, which are not distributed here.
