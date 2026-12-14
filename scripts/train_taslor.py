#!/usr/bin/env python3
"""Minimal TaSLoR training entrypoint.

This is a portable release entrypoint derived from the frozen Wildlife5 A3
training protocol. It does not bundle data or weights. Set --q1-area from the
TRAIN split of the dataset you are allowed to use.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from pathlib import Path

EXPECTED_VERSION = "8.4.102"
EXPECTED_PATCHED_LOSS_SHA256 = "d821295ffe51b6ca22f856641b54f8abd2928b379fc2f44f0aebabb9a31a0144"
EXPECTED_TAL_SHA256 = "67a45a16c8280c470ecf3c6ad2fa829cd6ee3c25b42dc3435452e4bd84ae95cc"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(description="Train YOLO11n with the frozen TaSLoR (A3) loss patch.")
    p.add_argument("--data", required=True, help="Your dataset YAML.")
    p.add_argument("--model", required=True, help="A legally obtained YOLO11n checkpoint or model YAML.")
    p.add_argument("--q1-area", required=True, type=float, help="TRAIN-only q1 area threshold for this dataset.")
    p.add_argument("--seed", type=int, default=42)
    p.add_argument("--device", default="0")
    p.add_argument("--project", default="runs/taslor")
    p.add_argument("--name", default=None)
    p.add_argument("--workers", type=int, default=4, help="Dataloader workers; formal Wildlife5 runs used 4.")
    return p.parse_args()


def main() -> None:
    args = parse_args()
    if not (args.q1_area > 0):
        raise SystemExit("--q1-area must be positive")

    # Must be set before trainer/criterion construction. Setting before import
    # also makes accidental reuse of an already-created criterion less likely.
    os.environ["PAPER6_SSCL_MODE"] = "a3"
    os.environ["PAPER6_Q1_AREA"] = repr(args.q1_area)
    os.environ["PAPER6_SSCL_GAMMA"] = "1.0"
    os.environ["PAPER6_SSCL_SMAX"] = "2.0"
    os.environ["PAPER6_SSCL_EPS"] = "1e-12"

    import ultralytics
    import ultralytics.utils.loss as loss_mod
    import ultralytics.utils.tal as tal_mod
    from ultralytics import YOLO

    loss_path = Path(loss_mod.__file__).resolve()
    tal_path = Path(tal_mod.__file__).resolve()
    loss_sha = sha256_file(loss_path)
    tal_sha = sha256_file(tal_path)

    if ultralytics.__version__ != EXPECTED_VERSION:
        raise RuntimeError(
            f"Expected Ultralytics {EXPECTED_VERSION}, got {ultralytics.__version__} from {ultralytics.__file__}"
        )
    if loss_sha != EXPECTED_PATCHED_LOSS_SHA256:
        raise RuntimeError(
            "Runtime ultralytics/utils/loss.py is not the frozen TaSLoR-patched file. "
            f"Got {loss_sha} at {loss_path}"
        )
    if tal_sha != EXPECTED_TAL_SHA256:
        raise RuntimeError(
            "Runtime ultralytics/utils/tal.py does not match the frozen upstream file. "
            f"Got {tal_sha} at {tal_path}"
        )

    name = args.name or f"taslor_seed{args.seed}"
    train_kwargs = dict(
        data=args.data,
        imgsz=640,
        epochs=200,
        patience=30,
        batch=32,
        optimizer="AdamW",
        lr0=0.001111,
        lrf=0.01,
        momentum=0.9,
        weight_decay=0.0005,
        warmup_epochs=3.0,
        box=7.5,
        cls=0.5,
        dfl=1.5,
        close_mosaic=10,
        amp=True,
        deterministic=True,
        seed=args.seed,
        pretrained=True,
        device=args.device,
        project=args.project,
        name=name,
        workers=args.workers,
        plots=False,
    )

    print(f"Ultralytics: {ultralytics.__version__} ({Path(ultralytics.__file__).resolve()})")
    print(f"Verified patched loss.py SHA256: {loss_sha}")
    print(f"Verified unchanged tal.py SHA256: {tal_sha}")
    print("TaSLoR mode: a3")
    print(f"TRAIN-only q1 area: {args.q1_area}")

    model = YOLO(args.model)
    model.train(**train_kwargs)


if __name__ == "__main__":
    main()
