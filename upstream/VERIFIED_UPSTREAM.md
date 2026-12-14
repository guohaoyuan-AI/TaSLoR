# Verified upstream source identity

The frozen TaSLoR patch is tied to the following public Ultralytics snapshot:

- Repository: `ultralytics/ultralytics`
- Commit: `e24cfa86e70fd288f5800fec746b038679220c72`
- `ultralytics.__version__`: `8.4.102`
- `ultralytics/utils/loss.py` SHA256 (pristine): `955c7ea94499ece609d641246bef7355cad2619d0b7aee4016ffd466ca1034cc`
- `ultralytics/utils/tal.py` SHA256: `67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc`
- `ultralytics/__init__.py` SHA256: `24f49e60106a484caeb78cf5eed8e7eea30ccc5bf5cc62cf11c500fda1206f87`
- `LICENSE` SHA256: `0d96a4ff68ad6d4b6f1f30f713b18d5184912ba8dd389f86aa7710db079abcb0`
- `LICENSE` identifies the upstream source as GNU Affero General Public License v3.

The project-provided `ultralytics-main.zip` has the same commit in its ZIP archive comment. Its `loss.py`, `tal.py`, `__init__.py`, and `LICENSE` hashes match the files fetched from the public GitHub commit above.

Applying `method/taslor_frozen_loss.patch` to that pristine `loss.py` produces:

`d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144`

The patch leaves `tal.py` unchanged.

## Reconstruct the patched source tree

```bash
git clone https://github.com/ultralytics/ultralytics.git
cd ultralytics
git checkout e24cfa86e70fd288f5800fec746b038679220c72

sha256sum ultralytics/utils/loss.py ultralytics/utils/tal.py
patch -p1 < /path/to/TaSLoR/method/taslor_frozen_loss.patch
sha256sum ultralytics/utils/loss.py ultralytics/utils/tal.py

python -m pip install -e .
```

Before training, verify that Python imports this patched checkout rather than another installed Ultralytics copy. `scripts/train_taslor.py` performs the version and two source-hash checks automatically.

This file records source identity only. It does not assert that the authors or institution have completed every legal or institutional approval needed for a public release.

## Final instance-source confirmation (2026-12-14)

A read-only export from the original experimental instance independently confirmed:

- actual frozen TaSLoR `loss.py`: `d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144`
- clean `loss.py`: `955c7ea94499ece609d641246bef7355cad2619d0b7aee4016ffd466ca1034cc`
- actual and clean `tal.py`: `67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc`
- frozen patch: `aa976abb395a23df9e6d9d2e050e8753af567894958fa858b347dee08056d1d7`

The instance evidence archive SHA256 was `9a216b4fa86f2e59e1b95209d8f0166c01bd9da23c193311148eb717421c2be6`. Its internal checksum manifest passed in full. No training or evaluation was run for this confirmation.
