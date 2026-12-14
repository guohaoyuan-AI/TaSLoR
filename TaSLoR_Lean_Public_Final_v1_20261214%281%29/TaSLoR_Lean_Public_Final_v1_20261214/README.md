# TaSLoR — Task-Aligned Scale-Aware Localization Reweighting

Minimal public research-code release for the frozen TaSLoR/A3 method used in the Paper6 wildlife-detection study. The release contains the actual frozen loss modification, a reproducible patch against the verified Ultralytics upstream commit, a portable training entrypoint, frozen evaluation code, public-safe configuration records, and aggregate result tables.

This package does **not** distribute Wildlife5 images, labels, image identifiers, geographic/site metadata, or pretrained/fine-tuned checkpoints.

## 1. Frozen implementation identity

TaSLoR is tied to the official Ultralytics repository at commit:

`e24cfa86e70fd288f5800fec746b038679220c72`

At that commit, `ultralytics.__version__ == 8.4.102`.

Verified pristine upstream hashes:

```text
955c7ea94499ece609d641246bef7355cad2619d0b7aee4016ffd466ca1034cc  ultralytics/utils/loss.py
67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc  ultralytics/utils/tal.py
```

Frozen TaSLoR artifacts in this release:

```text
aa976abb395a23df9e6d9d2e050e8753af567894958fa858b347dee08056d1d7  method/taslor_frozen_loss.patch
d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144  method/loss_taslor_frozen.py
```

Applying the patch to the verified pristine upstream `loss.py` produces the byte-identical frozen `method/loss_taslor_frozen.py`. `tal.py` remains unchanged.

## 2. Install the matching patched Ultralytics tree

Recommended route:

```bash
git clone https://github.com/ultralytics/ultralytics.git
cd ultralytics
git checkout e24cfa86e70fd288f5800fec746b038679220c72

sha256sum ultralytics/utils/loss.py ultralytics/utils/tal.py
patch -p1 < /path/to/TaSLoR/method/taslor_frozen_loss.patch
sha256sum ultralytics/utils/loss.py ultralytics/utils/tal.py

python -m pip install -e .
```

After patching, the hashes must be:

```text
d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144  ultralytics/utils/loss.py
67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc  ultralytics/utils/tal.py
```

For direct inspection, `method/loss_taslor_frozen.py` is the byte-identical frozen modified file recovered from the original experimental source tree. Do not substitute a newer Ultralytics release.

## 3. TaSLoR/A3 settings

The Wildlife5 paper setting is:

```bash
export PAPER6_SSCL_MODE=a3
export PAPER6_Q1_AREA=0.0407376117198501
export PAPER6_SSCL_GAMMA=1.0
export PAPER6_SSCL_SMAX=2.0
export PAPER6_SSCL_EPS=1e-12
```

`PAPER6_Q1_AREA` is the Wildlife5 **Train-only** q1 threshold from original unaugmented annotation-space normalized box area; it is not a universal constant. During training, the frozen patch reconstructs assigned boxes as `target_bboxes * stride`, normalizes box width/height by the network input dimensions, computes the corresponding linear scale, and applies the A3 weight there. The frozen q2 threshold is used for diagnostic/evaluation grouping, not for A3 training weighting.

For another dataset, derive q1 from that dataset's Train split only. WAID used its own Train-only q1 rather than the Wildlife5 value.

TaSLoR preserves native TAL positive selection and the TAL-derived base localization weight. It changes the numerator weighting of CIoU and DFL through inverse-scale modulation and mini-batch supervision-budget normalization, retains the native regression denominator, leaves classification unchanged, and introduces no inference-graph module.

## 4. Minimal training entrypoint

Use your own licensed dataset YAML and legally obtained YOLO11n model/weights:

```bash
python /path/to/TaSLoR/scripts/train_taslor.py \
  --data /path/to/your_data.yaml \
  --model /path/to/yolo11n.pt \
  --q1-area 0.0407376117198501 \
  --seed 42 \
  --device 0
```

Before trainer/criterion construction, the entrypoint sets the frozen A3 environment variables. It then verifies:

1. Ultralytics version `8.4.102`;
2. runtime patched `loss.py` SHA256 `d821295f...0144`;
3. unchanged `tal.py` SHA256 `67a45a16...95cc`.

The entrypoint uses the recovered formal Wildlife5 protocol: 640×640 input, up to 200 epochs, patience 30, batch 32, 4 dataloader workers, AdamW, `lr0=0.001111`, `lrf=0.01`, momentum 0.9, weight decay 0.0005, three warm-up epochs, box/cls/DFL gains 7.5/0.5/1.5, `close_mosaic=10`, AMP and deterministic mode enabled, and plots disabled. Formal paper seeds were 42, 43, and 44. See `configs/wildlife5_training_protocol_public.yaml` for the public-safe projection of the original three `args.yaml` files.

This package cannot reproduce Wildlife5 numerically without the restricted dataset and original checkpoint provenance; it reproduces the frozen method implementation and training protocol.

## 5. Evaluation components

`evaluation/group_ap_evaluator.py` is the unchanged frozen scale-group AP evaluator used by the study.

`evaluation/group_ap_from_json.py` is a portable release helper, not the historical experiment entrypoint:

```bash
python evaluation/group_ap_from_json.py \
  --gt-json your_gt_records.json \
  --det-json your_detections.json \
  --group G1 --classes 0 1 2 3 4 \
  --output group_ap.json
```

It does not run YOLO inference, calculate matched-IoU, or reproduce every paper endpoint.

## 6. Included aggregate evidence

- `results/wildlife5_cleanval_paired_deltas.csv`
- `results/wildlife5_cleantest_per_seed.csv`
- `results/wildlife5_a8_bootstrap_summary.csv`
- `results/wildlife5_tal_group_level_corrected_v2_2.csv`
- `results/waid_val_per_seed.csv`
- `results/waid_g1_per_seed.csv`

WAID results are validation-only; WAID Test was not accessed. Wildlife5 Clean-Test G1 AP transfer was mixed, and the formal image-level matched-IoU bootstrap interval narrowly included zero. The release must not be described as evidence of uniform or statistically significant accuracy improvement.

## 7. Historical supplementary-helper scope

A later manuscript-side P17 handoff referenced a separate `Supplementary_Code_S1_TaSLoR_Core.zip` containing a small reference helper and tests. That historical archive was not present in the surviving experimental assets and is **not** represented as recovered here. It was not the runtime implementation used to train TaSLoR.

The authoritative executable research implementation in this release is the byte-verified `method/taslor_frozen_loss.patch` / `method/loss_taslor_frozen.py` pair plus the verified upstream commit. No substitute helper has been fabricated.

## 8. License, provenance, and integrity

The package carries the GNU AGPL v3 license text corresponding to the verified Ultralytics upstream snapshot. See `NOTICE.md`, `PROVENANCE.md`, `SOURCE_CHECKSUMS.csv`, `RELEASE_AUDIT.md`, and `SHA256SUMS.txt` for attribution, provenance, source hashes, and release checks.

No new model training, inference, evaluation, or Test access was performed while preparing this public release.
