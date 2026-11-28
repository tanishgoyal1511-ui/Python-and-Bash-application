"""Plain-text tables and CSV/JSON export."""
import csv
import json
import os


def fmt(x):
    return f"{x:.2f}" if isinstance(x, float) else str(x)


def table(headers, rows, title=None):
    cells = [[fmt(c) for c in r] for r in rows]
    widths = [max([len(str(h))] + [len(r[i]) for r in cells]) for i, h in enumerate(headers)]
    line = "+" + "+".join("-" * (w + 2) for w in widths) + "+"
    def row(vals):
        return "| " + " | ".join(str(v).ljust(w) for v, w in zip(vals, widths)) + " |"
    out = ([title] if title else []) + [line, row(headers), line] + [row(r) for r in cells] + [line]
    return "\n".join(out)


def write_csv(path, headers, rows):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(headers)
        w.writerows(rows)
    return path


def write_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as fh:
        json.dump(obj, fh, indent=2)
    return path
