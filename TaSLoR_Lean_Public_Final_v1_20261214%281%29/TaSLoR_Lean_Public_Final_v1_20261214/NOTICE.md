# Attribution and License Notice

This release contains a modification to Ultralytics YOLO source code and research-written evaluation/release utilities.

Verified upstream identity:

- repository: `https://github.com/ultralytics/ultralytics`
- commit: `e24cfa86e70fd288f5800fec746b038679220c72`
- version: `8.4.102`
- upstream license at that snapshot: GNU Affero General Public License v3

The bundled `LICENSE` is the AGPL-3.0 license text retained from the verified upstream snapshot. `method/loss_taslor_frozen.py` is a modified Ultralytics source file and `method/taslor_frozen_loss.patch` contains upstream source context; both are distributed with the corresponding attribution and license notice.

The release intentionally excludes private Wildlife5 imagery, labels, image identifiers, geographic/site metadata, and model checkpoints. Users are responsible for obtaining their own lawful data and model weights and for complying with the upstream license and any institutional release policies applicable to their use.

`evaluation/group_ap_from_json.py` and `scripts/train_taslor.py` are portable release helpers and were not historical experiment entrypoints.
