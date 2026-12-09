"""Validate an ordered quadrilateral used for AR object placement."""

import argparse
import json
import math
import sys
from pathlib import Path


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def dot(a, b):
    return sum(x * y for x, y in zip(a, b))


def cross(a, b):
    ax, ay, az = a
    bx, by, bz = b
    return ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx


def measure(corners):
    """Measure plane deviation, right-angle error, and opposite-edge mismatch."""
    if not isinstance(corners, list) or len(corners) != 4:
        raise ValueError("expected four corners in perimeter order")
    for corner in corners:
        if not isinstance(corner, list) or len(corner) != 3:
            raise ValueError("each corner must be an [x, y, z] list")
        if any(type(value) not in (int, float) or not math.isfinite(value) for value in corner):
            raise ValueError("coordinates must be finite numbers")

    edges = [subtract(corners[(i + 1) % 4], corners[i]) for i in range(4)]
    lengths = [math.hypot(*edge) for edge in edges]
    if any(length == 0 or not math.isfinite(length) for length in lengths):
        raise ValueError("edge lengths must be finite and nonzero")

    directions = [tuple(value / length for value in edge) for edge, length in zip(edges, lengths)]
    normal = cross(directions[0], directions[3])
    normal_length = math.hypot(*normal)
    if normal_length < 1e-8:
        raise ValueError("corners 1, 2, and 4 do not define a stable plane")
    unit_normal = tuple(value / normal_length for value in normal)

    plane_distance = abs(dot(subtract(corners[2], corners[0]), unit_normal))
    if not math.isfinite(plane_distance):
        raise ValueError("coordinates exceed the supported numeric range")
    largest_angle_error = max(
        math.degrees(math.asin(min(1.0, abs(dot(direction, directions[(i + 1) % 4])))))
        for i, direction in enumerate(directions)
    )
    opposite_edge_error = max(
        abs(lengths[i] - lengths[i + 2]) / max(lengths[i], lengths[i + 2])
        for i in range(2)
    )
    return {
        "plane_distance_m": plane_distance,
        "max_angle_error_deg": largest_angle_error,
        "max_opposite_edge_error_ratio": opposite_edge_error,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", nargs="?", default="-", help="JSON file path or - for standard input")
    parser.add_argument("--plane-tolerance", type=float, default=0.02, help="plane tolerance in meters")
    parser.add_argument("--angle-tolerance", type=float, default=5, help="angle tolerance in degrees")
    parser.add_argument("--edge-tolerance", type=float, default=0.05, help="opposite-edge tolerance as a ratio")
    args = parser.parse_args()
    tolerances = (args.plane_tolerance, args.angle_tolerance, args.edge_tolerance)
    limits = (math.inf, 90, 1)
    if any(not math.isfinite(value) or not 0 <= value < limit for value, limit in zip(tolerances, limits)):
        parser.error("tolerances must be finite and non-negative, with angle < 90 and edge ratio < 1")

    try:
        raw_input = sys.stdin.read() if args.input == "-" else Path(args.input).read_text(encoding="utf-8")
        metrics = measure(json.loads(raw_input))
    except (OSError, ValueError, OverflowError) as error:
        parser.error(str(error))

    passes = all(value <= tolerance for value, tolerance in zip(metrics.values(), tolerances))
    print(json.dumps({"passes": passes, **metrics}, indent=2, allow_nan=False))
    return 0 if passes else 1


if __name__ == "__main__":
    sys.exit(main())
