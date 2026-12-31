"""Offline comparison of two lists of identified 3D member centerlines."""
import argparse
import json
import math
import sys
from pathlib import Path

MAX_INPUT_BYTES = 16 * 1024 * 1024
MAX_ABS_COORD_MM = 1e9


def _number(value, name):
    if type(value) not in (int, float) or not -MAX_ABS_COORD_MM <= value <= MAX_ABS_COORD_MM:
        raise ValueError(f"{name}: expected a finite number within ±{MAX_ABS_COORD_MM:g}")
    return float(value)


def _point(value, name):
    if not isinstance(value, list) or len(value) != 3:
        raise ValueError(f"{name}: expected three coordinates")
    return tuple(_number(x, name) for x in value)


def _members(data):
    if not isinstance(data, dict) or data.get("unit") != "mm":
        raise ValueError("unit must be mm")
    items = data.get("members")
    if not isinstance(items, list):
        raise ValueError("members must be a list")
    result = {}
    for i, member in enumerate(items):
        if not isinstance(member, dict):
            raise ValueError(f"member {i}: expected an object")
        key = member.get("id")
        if not isinstance(key, str) or not key.strip():
            raise ValueError(f"member {i}: nonempty string id required")
        if key in result:
            raise ValueError(f"duplicate member ID: {key}")
        a = _point(member.get("start"), f"{key}.start")
        b = _point(member.get("end"), f"{key}.end")
        if a == b:
            raise ValueError(f"zero-length member: {key}")
        result[key] = (a, b)
    return result


def compare(reference, candidate, tolerance_mm=1.0):
    """Report differences in both directions. IDs must already be aligned."""
    tolerance = _number(tolerance_mm, "tolerance_mm")
    if tolerance < 0:
        raise ValueError("tolerance_mm cannot be negative")
    left, right = _members(reference), _members(candidate)
    missing = sorted(left.keys() - right.keys())
    unexpected = sorted(right.keys() - left.keys())
    changed, matched = [], []
    for key in sorted(left.keys() & right.keys()):
        a, b = left[key]
        c, d = right[key]
        direct = max(math.dist(a, c), math.dist(b, d))
        reverse = max(math.dist(a, d), math.dist(b, c))
        endpoint_error = min(direct, reverse)
        length_error = abs(math.dist(a, b) - math.dist(c, d))
        if max(endpoint_error, length_error) > tolerance:
            changed.append({
                "id": key,
                "endpoint_error_mm": endpoint_error,
                "length_error_mm": length_error,
            })
        else:
            matched.append(key)
    return {
        "unit": "mm",
        "tolerance_mm": tolerance,
        "missing": missing,
        "unexpected": unexpected,
        "changed": changed,
        "matched": matched,
        "ok": not (missing or unexpected or changed),
    }


def _load(path):
    def unique_keys(pairs):
        obj = {}
        for key, value in pairs:
            if key in obj:
                raise ValueError(f"duplicate JSON key: {key}")
            obj[key] = value
        return obj

    with Path(path).open("rb") as stream:
        raw = stream.read(MAX_INPUT_BYTES + 1)
    if len(raw) > MAX_INPUT_BYTES:
        raise ValueError("input exceeds 16 MiB")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=unique_keys)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("reference")
    parser.add_argument("candidate")
    parser.add_argument("--tolerance-mm", type=float, default=1.0)
    args = parser.parse_args(argv)
    try:
        report = compare(_load(args.reference), _load(args.candidate), args.tolerance_mm)
        print(json.dumps(report, ensure_ascii=True, indent=2, allow_nan=False))
    except (OSError, ValueError, RecursionError) as exc:
        print(f"Invalid input: {exc}", file=sys.stderr)
        return 2
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
