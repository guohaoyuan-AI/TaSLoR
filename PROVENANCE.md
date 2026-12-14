# Evidence provenance and transformation boundaries

## 1. Final source evidence

The final read-only source-evidence archive recovered from the original experimental instance had SHA256:

`9a216b4fa86f2e59e1b95209d8f0166c01bd9da23c193311148eb717421c2be6`

Its internal `SHA256SUMS.txt` verified successfully before preparation of this release.

Recovered source identities:

| Evidence artifact | SHA256 | Role |
|---|---|---|
| pristine Ultralytics `loss.py` | `955c7ea94499ece609d641246bef7355cad2619d0b7aee4016ffd466ca1034cc` | matching upstream 8.4.102 file |
| actual frozen TaSLoR `loss.py` | `d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144` | actual A3/TaSLoR training implementation |
| pristine/actual `tal.py` | `67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc` | unchanged TaskAlignedAssigner source |
| frozen patch | `aa976abb395a23df9e6d9d2e050e8753af567894958fa858b347dee08056d1d7` | transforms pristine `loss.py` into frozen TaSLoR `loss.py` |
| formal seed42 `args.yaml` | `05f833b9e75d45fb996324f15a034a1d78774ac80f0efe37808f29b0f7b55dc5` | original formal Wildlife5 A3 configuration |
| formal seed43 `args.yaml` | `b88cdd0145b1724306b41f8a159dfb6392dfbbdc75c0a060185038b01da15af2` | original confirmatory configuration |
| formal seed44 `args.yaml` | `33fee91c4596097c6da63f3cafdd63b01b925236a01fe26af86bf992e3412578` | original confirmatory configuration |

The original `args.yaml` files contained private absolute paths and are therefore not redistributed verbatim. Their public-safe common protocol is recorded in `configs/wildlife5_training_protocol_public.yaml`.

## 2. Packaged-file provenance

| Packaged file | Source / evidence | Processing |
|---|---|---|
| `method/taslor_frozen_loss.patch` | original frozen release patch + instance evidence | Byte-identical; SHA verified. |
| `method/loss_taslor_frozen.py` | recovered actual experimental source | Byte-identical copy of actual frozen TaSLoR `loss.py`. |
| `evaluation/group_ap_evaluator.py` | frozen evaluator artifact | Byte-identical, frozen SHA verified. |
| `evaluation/group_ap_from_json.py` | release utility | Portable wrapper; not a historical experiment entrypoint. |
| `configs/wildlife5_thresholds_public.json` | frozen threshold JSON | Public projection retaining q1/q2 and group counts while removing private paths/site-adjacent metadata. |
| `configs/wildlife5_training_protocol_public.yaml` | recovered seed42/43/44 `args.yaml` | Public-safe common protocol; private paths/checkpoint locations removed. |
| `results/wildlife5_cleanval_paired_deltas.csv` | frozen Wildlife5 3-seed evidence | Transformed aggregate table, not raw per-image data. |
| `results/wildlife5_cleantest_per_seed.csv` | six frozen Clean-Test summary records | Same-seed baseline/TaSLoR values and paired differences; no rerun. |
| `results/wildlife5_a8_bootstrap_summary.csv` | frozen bootstrap summary | Extracted frozen summary; no new bootstrap. |
| `results/wildlife5_tal_group_level_corrected_v2_2.csv` | corrected TAL audit group CSV | Byte-identical corrected group-level CSV. |
| `results/waid_val_per_seed.csv` | frozen WAID validation CSV | Byte-identical. |
| `results/waid_g1_per_seed.csv` | frozen WAID G1 validation CSV | Byte-identical. |
| `scripts/train_taslor.py` | frozen implementation hashes + recovered formal training args | New portable entrypoint; no private paths; runtime source identity is checked before training. |

## 3. Historical Code S1 note

A later manuscript-side P17 handoff referenced `Supplementary_Code_S1_TaSLoR_Core.zip` containing a separate reference helper and tests. That archive was not found in the surviving experimental assets. It was not the actual training implementation and is not claimed to be included in this release. No replacement was fabricated.

The executable method provenance is therefore anchored to the actual recovered modified `loss.py`, the byte-identical patch, the matching pristine upstream source, and the recovered formal training configurations.
