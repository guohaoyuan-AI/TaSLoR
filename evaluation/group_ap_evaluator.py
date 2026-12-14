from dataclasses import dataclass
from typing import Dict, List, Sequence
import numpy as np


@dataclass(frozen=True)
class GT:
    image_id: str
    cls: int
    box: Sequence[float]       # xyxy
    group: str                 # G1/G2/G3


@dataclass(frozen=True)
class Det:
    image_id: str
    cls: int
    box: Sequence[float]       # xyxy
    conf: float


def box_iou_xyxy(a, b):
    ax1, ay1, ax2, ay2 = map(float, a)
    bx1, by1, bx2, by2 = map(float, b)

    iw = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    ih = max(0.0, min(ay2, by2) - max(ay1, by1))
    inter = iw * ih

    aa = max(0.0, ax2 - ax1) * max(0.0, ay2 - ay1)
    ba = max(0.0, bx2 - bx1) * max(0.0, by2 - by1)

    union = aa + ba - inter

    if union <= 0:
        return 0.0

    return inter / union


def ap101(recalls, precisions):
    """
    COCO-style 101-point interpolation over recall grid [0, 1].
    """
    recalls = np.asarray(recalls, dtype=np.float64)
    precisions = np.asarray(precisions, dtype=np.float64)

    if recalls.size == 0:
        return 0.0

    # Precision envelope.
    mpre = np.maximum.accumulate(precisions[::-1])[::-1]

    grid = np.linspace(0.0, 1.0, 101)
    vals = []

    for r in grid:
        mask = recalls >= r

        if np.any(mask):
            vals.append(float(np.max(mpre[mask])))
        else:
            vals.append(0.0)

    return float(np.mean(vals))


def evaluate_class_at_iou(
    gts: List[GT],
    dets: List[Det],
    cls: int,
    target_group: str,
    iou_thr: float,
):
    """
    Frozen group-aware semantics:

    target_group GT:
        normal TP/FN candidates.

    all other groups:
        ignored GT.

    Matching priority:
        1. unmatched target GT, highest IoU >= threshold
        2. unmatched ignored GT, highest IoU >= threshold
        3. otherwise FP

    Both target and ignored GT are one-to-one.

    Returns AP plus detailed bookkeeping.
    """

    gt_by_img: Dict[str, List[GT]] = {}

    for g in gts:
        if g.cls == cls:
            gt_by_img.setdefault(g.image_id, []).append(g)

    target_total = sum(
        1
        for gs in gt_by_img.values()
        for g in gs
        if g.group == target_group
    )

    # AP undefined for classes without target GT.
    if target_total == 0:
        return {
            "defined": False,
            "ap": None,
            "target_gt": 0,
            "tp": 0,
            "fp": 0,
            "ignored_det": 0,
            "fn": 0,
            "records": [],
        }

    matched_target = {
        img: set()
        for img in gt_by_img
    }

    matched_ignore = {
        img: set()
        for img in gt_by_img
    }

    cls_dets = sorted(
        [d for d in dets if d.cls == cls],
        key=lambda d: (-float(d.conf), d.image_id),
    )

    records = []

    for det in cls_dets:
        gs = gt_by_img.get(det.image_id, [])

        # ----------------------------------------------------
        # 1. TARGET MATCH FIRST
        # ----------------------------------------------------
        target_candidates = []

        for idx, gt in enumerate(gs):
            if gt.group != target_group:
                continue

            if idx in matched_target.get(det.image_id, set()):
                continue

            iou = box_iou_xyxy(det.box, gt.box)

            if iou >= iou_thr:
                target_candidates.append((iou, idx))

        if target_candidates:
            target_candidates.sort(reverse=True)
            best_iou, best_idx = target_candidates[0]

            matched_target[det.image_id].add(best_idx)

            records.append({
                "conf": float(det.conf),
                "status": "TP",
                "iou": float(best_iou),
            })

            continue

        # ----------------------------------------------------
        # 2. IGNORED-GT MATCH
        # ----------------------------------------------------
        ignore_candidates = []

        for idx, gt in enumerate(gs):
            if gt.group == target_group:
                continue

            if idx in matched_ignore.get(det.image_id, set()):
                continue

            iou = box_iou_xyxy(det.box, gt.box)

            if iou >= iou_thr:
                ignore_candidates.append((iou, idx))

        if ignore_candidates:
            ignore_candidates.sort(reverse=True)
            best_iou, best_idx = ignore_candidates[0]

            matched_ignore[det.image_id].add(best_idx)

            records.append({
                "conf": float(det.conf),
                "status": "IGNORE",
                "iou": float(best_iou),
            })

            continue

        # ----------------------------------------------------
        # 3. FP
        # ----------------------------------------------------
        records.append({
            "conf": float(det.conf),
            "status": "FP",
            "iou": 0.0,
        })

    # Ignore detections do not enter PR sequence.
    scored = [
        r
        for r in records
        if r["status"] != "IGNORE"
    ]

    tp_arr = np.asarray(
        [1 if r["status"] == "TP" else 0 for r in scored],
        dtype=np.float64,
    )

    fp_arr = np.asarray(
        [1 if r["status"] == "FP" else 0 for r in scored],
        dtype=np.float64,
    )

    if len(scored):
        tp_cum = np.cumsum(tp_arr)
        fp_cum = np.cumsum(fp_arr)

        recalls = tp_cum / target_total

        precisions = tp_cum / np.maximum(
            tp_cum + fp_cum,
            1e-12,
        )

        ap = ap101(recalls, precisions)

        tp = int(tp_cum[-1])
        fp = int(fp_cum[-1])

    else:
        recalls = np.asarray([], dtype=np.float64)
        precisions = np.asarray([], dtype=np.float64)

        ap = 0.0
        tp = 0
        fp = 0

    ignored_det = sum(
        r["status"] == "IGNORE"
        for r in records
    )

    fn = target_total - tp

    return {
        "defined": True,
        "ap": float(ap),
        "target_gt": int(target_total),
        "tp": int(tp),
        "fp": int(fp),
        "ignored_det": int(ignored_det),
        "fn": int(fn),
        "records": records,
        "recall": recalls.tolist(),
        "precision": precisions.tolist(),
    }


def evaluate_group_ap(
    gts: List[GT],
    dets: List[Det],
    target_group: str,
    classes: Sequence[int],
    iou_thresholds: Sequence[float],
):
    """
    Macro-average AP over classes that have >=1 target-group GT.
    """

    per_iou = {}

    for thr in iou_thresholds:
        class_results = {}

        defined_aps = []

        for cls in classes:
            r = evaluate_class_at_iou(
                gts=gts,
                dets=dets,
                cls=cls,
                target_group=target_group,
                iou_thr=float(thr),
            )

            class_results[int(cls)] = r

            if r["defined"]:
                defined_aps.append(r["ap"])

        mean_ap = (
            float(np.mean(defined_aps))
            if defined_aps
            else None
        )

        per_iou[float(thr)] = {
            "mean_ap": mean_ap,
            "classes": class_results,
            "n_defined_classes": len(defined_aps),
        }

    return per_iou
