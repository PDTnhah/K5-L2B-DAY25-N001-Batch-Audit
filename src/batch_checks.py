"""Run box rules and lot rules over a group's six lots, then write batch_report.json.

    python src/batch_checks.py data --out ket-qua/batch_report.json --flags ket-qua/flags.csv
    python src/batch_checks.py data --fixed ket-qua --out ket-qua/batch_report_sau_sua.json

`data` holds lo1 … lo6 from the coach's zip, each with prelabel.json and lidar/<frame>.bin.
With --fixed DIR, a lot whose DIR/lo<n>_fixed.json exists is read from that file instead.

Two kinds of rules, found by name:
  rule_*(box, ctx)        -> list of E codes for one box
  batch_rule_*(lot, ctx)  -> {"flag": bool, "type": "L-…", "evidence": {...}} for a whole lot
`lot` is the list of every box in the lot (all frames). `ctx` gives ctx.points_in(box),
ctx.ground_z(box) and ctx.neighbors(box, r), each read from the frame the box belongs to.
The starter ships three box rules from Day 24 and ONE lot rule (median box base per class).
The other lot rules, and the thresholds, are the group's work: write them from audit_plan.md.
"""

import argparse
import csv
import json
import math
from pathlib import Path
import re
import statistics
import sys

import numpy as np

# Table 4.3: (min, max) of length, width, height in metres
SIZES = {
    "Car": ((3.8, 5.3), (1.7, 2.1), (1.4, 2.1)),
    "Truck": ((2.0, 16.0), (1.5, 2.6), (0.8, 4.1)),
    "Bus": ((10.0, 18.5), (2.5, 3.1), (3.0, 3.5)),
    "Cyclist": ((1.6, 3.5), (0.5, 1.5), (1.4, 2.0)),
    "Pedestrian": ((0.3, 0.9), (0.3, 0.9), (0.9, 1.95)),
}
# Median box base (z - h/2) per class over the VF reference labels, in metres
REF_BASE = {"Car": -1.74, "Truck": -1.65, "Bus": -1.73, "Cyclist": -1.56, "Pedestrian": -1.46}
LOT_TYPES = ("L-YAW", "L-SIZE", "L-Z", "L-XY", "L-OTHER", "L-NONE")
MAX_RANGE = 50.0

# ---- Thresholds of the group's lot rules (N001). Change one -> tell P1, note it in audit_plan.md. ----
MIN_BOXES = 5                                  # a class is judged only with at least this many boxes in the lot
TYPICAL_SIZE = {"Car": (4.42, 1.80, 1.55)}     # README; other classes use the median of the other lots
SIZE_DEV = 0.15                                # L-SIZE: median l/w/h off the reference by more than 15 %
SIZE_INSIDE_MIN = 0.50                         # L-SIZE: or fewer than 50 % of boxes inside Table 4.3 (audit_plan) …
SIZE_INSIDE_GAP = 0.30                         # … and at least 30 points below the other lots (Car is ~55 % everywhere)
XY_SHIFT = 0.30                                # L-XY: class shift off the other lots' shift by > 0.3 m (length of dx, dy)
XY_MARGIN = 0.5                                # grow the footprint so a shifted box still holds its whole object
XY_MIN_POINTS = 10                             # boxes with fewer object points are left out of L-XY
XY_OUTLIER = 0.6                               # boxes whose offset misses the fit by > 0.6 m are refitted without
XY_MIN_LOTS = 2                                # judge a class only when at least 2 other lots have it
YAW_RADIUS = 8.0                               # L-YAW: nearest Car within 8 m of the Cyclist
YAW_REVERSE = math.radians(135)                # a Cyclist more than 135° off that Car counts as reversed
YAW_RATIO = 0.30                               # L-YAW: more than 30 % of those Cyclists reversed
E6_MARGIN = 0.25                               # L-OTHER: E6 share above the other lots' median by > 25 points


class LotContext:
    """Point clouds and boxes of one lot. Every method takes a box and uses that box's frame.

    run() also fills `lots` (every lot of the run: name -> (boxes, ctx)) and a `shared` cache,
    so a lot rule can compare its lot with the others through across_lots().
    """

    def __init__(self, lot_dir, boxes, name=None):
        self.lot_dir = Path(lot_dir)
        self.name = name or self.lot_dir.name
        self.lots = {self.name: (boxes, self)}
        self.shared = {}
        self.by_frame = {}
        for box in boxes:
            self.by_frame.setdefault(box["frame"], []).append(box)
        self._points = {}

    def points(self, frame):
        if frame not in self._points:
            path = self.lot_dir / "lidar" / f"{frame}.bin"
            if not path.is_file() or not path.stat().st_size or path.stat().st_size % 16:
                raise ValueError(f"{path}: thiếu hoặc sai kích thước BIN (float32 x 4)")
            self._points[frame] = np.fromfile(path, dtype="<f4").reshape(-1, 4)
        return self._points[frame]

    def footprint(self, box):
        pts = self.points(box["frame"])
        dx, dy = pts[:, 0] - box["x"], pts[:, 1] - box["y"]
        c, s = math.cos(box["yaw"]), math.sin(box["yaw"])
        return pts, abs(c * dx + s * dy), abs(-s * dx + c * dy)

    def points_in(self, box):
        pts, u, v = self.footprint(box)
        return pts[(u <= box["l"] / 2) & (v <= box["w"] / 2) & (abs(pts[:, 2] - box["z"]) <= box["h"] / 2)]

    def ground_z(self, box):
        """5th percentile of the ring 0–4 m around the footprint, or None when the ring is too sparse."""
        pts, u, v = self.footprint(box)
        l, w = box["l"] / 2, box["w"] / 2
        z = pts[(u <= l + 4) & (v <= w + 4) & ((u > l) | (v > w)), 2]
        if len(z) < 12:
            return None
        ground = float(np.percentile(z, 5))
        if np.count_nonzero((z >= ground - 0.1) & (z <= ground + 0.15)) < 12:
            return None
        return ground

    def neighbors(self, box, radius):
        return [o for o in self.by_frame.get(box["frame"], ()) if o is not box
                and math.hypot(o["x"] - box["x"], o["y"] - box["y"]) <= radius]


def base(box):
    return box["z"] - box["h"] / 2


# ---- Box rules (Day 24). Each returns a list of E codes. ----

def rule_base(box, ctx):
    ground = ctx.ground_z(box)
    return ["E2"] if ground is not None and abs(base(box) - ground) > 0.3 else []


def rule_size(box, ctx):
    bounds = [(low * 0.85, high * 1.15) for low, high in SIZES[box["label"]]]
    return ["E3"] if any(not low <= box[k] <= high for k, (low, high) in zip("lwh", bounds)) else []


def rule_points(box, ctx):
    # Few points are a reason to look for E6, but a real object far away or occluded also has few.
    return ["E6"] if len(ctx.points_in(box)) < 5 else []


# ---- Lot rules. Each returns {"flag", "type", "evidence"}. ----

def batch_rule_base(lot, ctx):
    """Example: median box base per class against REF_BASE. Threshold 0.25 m is a placeholder."""
    evidence, flag = {}, False
    for cls, ref in REF_BASE.items():
        values = [base(b) for b in lot if b["label"] == cls]
        if len(values) < 5:
            continue
        median = round(statistics.median(values), 3)
        evidence[f"median_base_{cls.lower()}"] = median
        evidence[f"n_{cls.lower()}"] = len(values)
        if abs(median - ref) > 0.25:
            flag = True
            evidence[f"ref_{cls.lower()}"] = ref
    return {"flag": flag, "type": "L-Z" if flag else "L-NONE", "evidence": evidence}


# ---- Group N001 lot rules. Per class, classes with fewer than MIN_BOXES boxes are skipped. ----

def classes(lot):
    """Boxes of the lot by class, in Table 4.3 order, leaving out classes with fewer than MIN_BOXES."""
    groups = {cls: [b for b in lot if b["label"] == cls] for cls in SIZES}
    return {cls: group for cls, group in groups.items() if len(group) >= MIN_BOXES}


def across_lots(ctx, key, measure):
    """measure(boxes, ctx) for this lot and every other lot of the run, each computed once.

    Returns (value of this lot, {other lot: value}).
    """
    cache = ctx.shared.setdefault(key, {})
    for name, (boxes, other) in ctx.lots.items():
        if name not in cache:
            cache[name] = measure(boxes, other)
    return cache[ctx.name], {name: value for name, value in cache.items() if name != ctx.name}


def others_median(others, cls, field):
    values = [m[cls][field] for m in others.values() if cls in m and m[cls][field] is not None]
    return round(statistics.median(values), 3) if values else None


def measure_size(lot, ctx):
    out = {}
    for cls, group in classes(lot).items():
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        out[cls] = {"n": len(group), "inside": round(inside / len(group), 3),
                    **{k: round(statistics.median(b[k] for b in group), 3) for k in "lwh"}}
    return out


def batch_rule_size(lot, ctx):
    """L-SIZE: median l, w, h per class against the typical size (Car) or the other lots' median
    (other classes), and the share of boxes inside Table 4.3 against the other lots.
    scale_* is the factor for fix_lot.py --scale-*."""
    mine, others = across_lots(ctx, "size", measure_size)
    evidence, flag = {}, False
    for cls, m in mine.items():
        c = cls.lower()
        evidence[f"n_{c}"] = m["n"]
        evidence[f"inside_4_3_{c}"] = m["inside"]
        ref_inside = others_median(others, cls, "inside")
        hit = (m["inside"] < SIZE_INSIDE_MIN and ref_inside is not None
               and ref_inside - m["inside"] > SIZE_INSIDE_GAP)
        if hit:
            evidence[f"ref_inside_4_3_{c}"] = ref_inside
        for i, k in enumerate("lwh"):
            evidence[f"median_{k}_{c}"] = m[k]
            ref = TYPICAL_SIZE[cls][i] if cls in TYPICAL_SIZE else others_median(others, cls, k)
            if ref is not None and abs(m[k] / ref - 1) > SIZE_DEV:
                hit = True
                evidence[f"ref_{k}_{c}"] = ref
                evidence[f"scale_{k}_{c}"] = round(ref / m[k], 3)
        flag |= hit
    if flag:
        evidence.update(threshold_dev=SIZE_DEV, threshold_inside_4_3=SIZE_INSIDE_MIN,
                        threshold_inside_gap=SIZE_INSIDE_GAP)
    return {"flag": flag, "type": "L-SIZE" if flag else "L-NONE", "evidence": evidence}


def object_points(box, ctx):
    """Points of the object around a box: footprint grown by XY_MARGIN, from 0.2 m above the ground
    (the box base when the ground is unknown) up to the box top. Unlike points_in, a shifted box
    still holds the whole object, so the offset is not halved."""
    pts, u, v = ctx.footprint(box)
    ground = ctx.ground_z(box)
    low = (base(box) if ground is None else ground) + 0.2
    keep = ((u <= box["l"] / 2 + XY_MARGIN) & (v <= box["w"] / 2 + XY_MARGIN)
            & (pts[:, 2] > low) & (pts[:, 2] <= base(box) + box["h"]))
    return pts[keep]


def fit_shift(rows):
    """Least squares over the boxes of one class: offset = (sx, sy) + pull * r, where offset is the box centre
    minus the centre of its points and r the unit vector from the sensor to the box. The points always sit on
    the sensor side (pull > 0); fitting the pull apart leaves (sx, sy), the shift shared by the whole class.
    Boxes that miss the first fit by more than XY_OUTLIER (a neighbour inside the margin …) are dropped once."""
    a = np.asarray(rows, dtype=float)

    def solve(k):
        n = len(k)
        design = np.zeros((2 * n, 3))
        design[:n, 0], design[n:, 1] = 1, 1
        design[:n, 2], design[n:, 2] = k[:, 2], k[:, 3]
        return np.linalg.lstsq(design, np.r_[k[:, 0], k[:, 1]], rcond=None)[0]

    sx, sy, pull = solve(a)
    used = len(a)
    miss = np.hypot(a[:, 0] - sx - pull * a[:, 2], a[:, 1] - sy - pull * a[:, 3])
    keep = miss <= XY_OUTLIER
    if keep.sum() >= MIN_BOXES and not keep.all():
        sx, sy, pull = solve(a[keep])
        used = int(keep.sum())
    return float(sx), float(sy), float(pull), used


def measure_center(lot, ctx):
    rows = {}
    for b in lot:
        pts = object_points(b, ctx)
        rng = math.hypot(b["x"], b["y"])
        if len(pts) >= XY_MIN_POINTS and rng > 0:
            rows.setdefault(b["label"], []).append((b["x"] - float(pts[:, 0].mean()),
                                                    b["y"] - float(pts[:, 1].mean()),
                                                    b["x"] / rng, b["y"] / rng))
    out = {}
    for cls in SIZES:
        if len(rows.get(cls, ())) >= MIN_BOXES:
            sx, sy, pull, used = fit_shift(rows[cls])
            out[cls] = {"n": used, "sx": round(sx, 3), "sy": round(sy, 3), "pull": round(pull, 3)}
    return out


def batch_rule_center(lot, ctx):
    """L-XY: shift (sx, sy) of the box centres from the centre of their points, per class, after fitting
    apart the pull of the points towards the sensor (fit_shift), compared with the same shift in the other
    lots. fix_dx/fix_dy are the values for fix_lot.py --dx/--dy."""
    mine, others = across_lots(ctx, "center", measure_center)
    evidence, flag = {}, False
    for cls, m in mine.items():
        c = cls.lower()
        evidence.update({f"n_xy_{c}": m["n"], f"shift_x_{c}": m["sx"], f"shift_y_{c}": m["sy"],
                         f"sensor_pull_{c}": m["pull"]})
        if sum(cls in o for o in others.values()) < XY_MIN_LOTS:
            continue
        ref_x, ref_y = others_median(others, cls, "sx"), others_median(others, cls, "sy")
        off = math.hypot(m["sx"] - ref_x, m["sy"] - ref_y)
        if off > XY_SHIFT:
            flag = True
            evidence.update({f"ref_shift_x_{c}": ref_x, f"ref_shift_y_{c}": ref_y, f"off_m_{c}": round(off, 3),
                             f"fix_dx_{c}": round(ref_x - m["sx"], 3), f"fix_dy_{c}": round(ref_y - m["sy"], 3)})
    if flag:
        evidence["threshold_m"] = XY_SHIFT
    return {"flag": flag, "type": "L-XY" if flag else "L-NONE", "evidence": evidence}


def angle_gap(a, b):
    """Smallest angle between two yaws, 0 … pi."""
    return abs((a - b + math.pi) % math.tau - math.pi)


def measure_yaw(lot, ctx):
    cyclists = [b for b in lot if b["label"] == "Cyclist"]
    near = reversed_ = 0
    for b in cyclists:
        cars = [o for o in ctx.neighbors(b, YAW_RADIUS) if o["label"] == "Car"]
        if not cars:
            continue
        car = min(cars, key=lambda o: math.hypot(o["x"] - b["x"], o["y"] - b["y"]))
        near += 1
        reversed_ += angle_gap(b["yaw"], car["yaw"]) > YAW_REVERSE
    return {"n": len(cyclists), "near": near, "reversed": reversed_,
            "ratio": round(reversed_ / near, 3) if near else None}


def batch_rule_yaw(lot, ctx):
    """L-YAW: share of Cyclists more than 135° off the nearest Car within 8 m. Only a sign:
    a Cyclist beside an oncoming car is legitimately reversed, so check the camera on >= 2 boxes."""
    mine, others = across_lots(ctx, "yaw", measure_yaw)
    evidence = {"n_cyclist": mine["n"], "n_cyclist_near_car": mine["near"],
                "n_cyclist_reversed": mine["reversed"], "reversed_ratio_cyclist": mine["ratio"]}
    ratios = [m["ratio"] for m in others.values() if m["ratio"] is not None and m["near"] >= MIN_BOXES]
    if ratios:
        evidence["others_median_ratio"] = round(statistics.median(ratios), 3)
    flag = mine["near"] >= MIN_BOXES and mine["ratio"] > YAW_RATIO
    if flag:
        evidence["threshold_ratio"] = YAW_RATIO
    return {"flag": flag, "type": "L-YAW" if flag else "L-NONE", "evidence": evidence}


def measure_ecodes(lot, ctx):
    out = {}
    for cls, group in classes(lot).items():
        counts = dict.fromkeys(("E2", "E3", "E6"), 0)
        for b in group:
            codes = set(rule_base(b, ctx) + rule_size(b, ctx) + rule_points(b, ctx))
            for code in counts:
                counts[code] += code in codes
        out[cls] = {"n": len(group), **{code: round(k / len(group), 3) for code, k in counts.items()}}
    return out


def batch_rule_ecodes(lot, ctx):
    """Share of boxes with E2, E3, E6 per class, to compare lots. E2 and E3 are judged by L-Z and L-SIZE;
    only an E6 share well above the other lots (many boxes with < 5 points: ghosts?) flags L-OTHER."""
    mine, others = across_lots(ctx, "ecodes", measure_ecodes)
    evidence, flag = {}, False
    for cls, m in mine.items():
        c = cls.lower()
        for code in ("E2", "E3", "E6"):
            evidence[f"rate_{code.lower()}_{c}"] = m[code]
        ref = others_median(others, cls, "E6")
        if ref is not None and m["E6"] - ref > E6_MARGIN:
            flag = True
            evidence[f"others_rate_e6_{c}"] = ref
    if flag:
        evidence["threshold_e6_margin"] = E6_MARGIN
    return {"flag": flag, "type": "L-OTHER" if flag else "L-NONE", "evidence": evidence}


def read_lot(path):
    """Boxes of one lot file. box_id is p<n>, the box's position in its frame, as prelabel.py push and to-csv use."""
    doc = json.loads(Path(path).read_text(encoding="utf-8"))
    boxes = []
    for frame, items in sorted(doc["frames"].items()):
        if re.fullmatch(r"s\d{2}f\d{2}", frame) is None:
            raise ValueError(f"{path}: tên frame không đúng dạng sSSfII: {frame}")
        for n, raw in enumerate(items, 1):
            box = {k: float(raw[src]) for k, src in
                   (("x", "x"), ("y", "y"), ("z", "z"), ("l", "length"), ("w", "width"), ("h", "height"))}
            box["yaw"] = float(raw["yaw"]) % math.tau
            if not all(map(math.isfinite, box.values())) or min(box["l"], box["w"], box["h"]) <= 0:
                raise ValueError(f"{path} frame {frame} hộp {n}: số không hữu hạn hoặc kích thước <= 0")
            if raw["label"] not in SIZES:
                raise ValueError(f"{path} frame {frame} hộp {n}: lớp lạ {raw['label']!r}")
            if math.hypot(box["x"], box["y"]) > MAX_RANGE:
                continue
            boxes.append(dict(box, frame=frame, label=raw["label"], score=raw.get("score"),
                              box_id=f"p{n}"))
    return boxes


def find_lots(data_dir, fixed_dir=None):
    lots = {}
    for lot_dir in sorted(Path(data_dir).glob("lo*"), key=lambda p: (len(p.name), p.name)):
        if re.fullmatch(r"lo\d+", lot_dir.name) and (lot_dir / "prelabel.json").is_file():
            fixed = Path(fixed_dir) / f"{lot_dir.name}_fixed.json" if fixed_dir else None
            lots[lot_dir.name] = (lot_dir, fixed if fixed and fixed.is_file() else lot_dir / "prelabel.json")
    if not lots:
        raise ValueError(f"{data_dir}: không thấy lo<n>/prelabel.json")
    return lots


def class_table(name, boxes):
    rows = []
    for cls in SIZES:
        group = [b for b in boxes if b["label"] == cls]
        if not group:
            continue
        med = {k: statistics.median(b[k] for b in group) for k in "lwh"}
        inside = sum(all(low <= b[k] <= high for k, (low, high) in zip("lwh", SIZES[cls])) for b in group)
        rows.append((name, cls, len(group), *(round(med[k], 2) for k in "lwh"),
                     round(inside / len(group), 2), round(statistics.median(base(b) for b in group), 2)))
    return rows


def run(lots):
    box_rules = [(n, f) for n, f in globals().items() if n.startswith("rule_") and callable(f)]
    lot_rules = [(n, f) for n, f in globals().items() if n.startswith("batch_rule_") and callable(f)]
    # Load every lot first so a lot rule can compare its lot with the others (across_lots).
    loaded, shared = {}, {}
    for name, (lot_dir, path) in lots.items():
        boxes = read_lot(path)
        loaded[name] = (boxes, LotContext(lot_dir, boxes, name))
    for _, ctx in loaded.values():
        ctx.lots, ctx.shared = loaded, shared
    report, flags, table, metrics = [], [], [], []
    for name, (boxes, ctx) in loaded.items():
        for box in boxes:
            for rule_name, rule in box_rules:
                flags.extend((name, box["frame"], box["box_id"], box["label"], code, rule_name)
                             for code in rule(box, ctx))
        entries, quiet = [], {}
        for rule_name, rule in lot_rules:
            result = rule(boxes, ctx)
            if result.get("type") not in LOT_TYPES or not isinstance(result.get("evidence", {}), dict):
                raise ValueError(f"{rule_name} trả type ngoài {LOT_TYPES} hoặc evidence không phải dict")
            metrics.append((name, rule_name, result["type"], result.get("evidence", {})))
            if result.get("flag"):
                entries.append({"lot": name, "flag": True, "type": result["type"],
                                "evidence": result.get("evidence", {}), "rule": rule_name})
            else:
                quiet.update(result.get("evidence", {}))
        # A lot without flags keeps the numbers of every rule, so it can be compared with the others.
        report.extend(entries or [{"lot": name, "flag": False, "type": "L-NONE", "evidence": quiet}])
        table.extend(class_table(name, boxes))
    return report, flags, table, metrics


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("data", type=Path, help="thư mục chứa lo1 … lo6")
    parser.add_argument("--fixed", type=Path, help="thư mục có lo<n>_fixed.json để dùng thay prelabel.json")
    parser.add_argument("--out", type=Path, default=Path("batch_report.json"))
    parser.add_argument("--flags", type=Path, help="ghi cờ từng box ra CSV")
    args = parser.parse_args()
    try:
        report, flags, table, metrics = run(find_lots(args.data, args.fixed))
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(2, f"{exc}\n")
    args.out.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if args.flags:
        with args.flags.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(("lot", "frame", "box_id", "class", "code", "rule"))
            writer.writerows(flags)
    print("lot | class | n | l | w | h | trong_bang_4_3 | base")
    for row in table:
        print(" | ".join(map(str, row)))
    print("\nlot | rule | type | evidence (every rule, flagged or not, to compare lots)")
    for name, rule_name, kind, evidence in metrics:
        print(f"{name} | {rule_name} | {kind} | {json.dumps(evidence)}")
    flagged = [f"{e['lot']}:{e['type']}" for e in report if e["flag"]]
    print(f"{len(flags)} cờ box, lô có cờ: {', '.join(flagged) or 'không'} -> {args.out}", file=sys.stderr)


if __name__ == "__main__":
    main()
