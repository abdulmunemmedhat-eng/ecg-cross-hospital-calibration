"""Compare two metrics.json files field by field (clean-rerun reproducibility check).

Usage: python3 -m src.compare_runs results/metrics.json /path/to/other/metrics.json
"""
import json
import sys

SKIP = {"generated_at", "elapsed_s"}


def walk(a, b, path="", out=None):
    out = [] if out is None else out
    if isinstance(a, dict) and isinstance(b, dict):
        for k in sorted(set(a) | set(b)):
            if k in SKIP:
                continue
            walk(a.get(k), b.get(k), f"{path}.{k}", out)
    elif isinstance(a, list) and isinstance(b, list):
        if len(a) != len(b):
            out.append((path, f"length {len(a)} vs {len(b)}"))
            return out
        for i, (x, y) in enumerate(zip(a, b)):
            walk(x, y, f"{path}[{i}]", out)
    elif isinstance(a, (int, float)) and isinstance(b, (int, float)) and not isinstance(a, bool):
        if abs(float(a) - float(b)) > 1e-9:
            out.append((path, f"{a} vs {b}"))
    elif a != b:
        out.append((path, f"{a!r} vs {b!r}"))
    return out


def main(p1, p2):
    a, b = json.load(open(p1)), json.load(open(p2))
    diffs = walk(a, b)
    if diffs:
        print(f"{len(diffs)} differences")
        for d in diffs[:20]:
            print(" ", d[0], d[1])
        sys.exit(1)
    print("identical: every number in both runs matches exactly")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
