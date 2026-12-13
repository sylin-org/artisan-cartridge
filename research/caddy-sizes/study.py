"""Reproduce the ACS caddy plan study. Run with --sync after editing donors.csv."""
import argparse
import csv
import json
import math
from pathlib import Path

HERE = Path(__file__).resolve().parent
TAG = '<script id="donors" type="application/json">'
WINDOWS = [(60, 90), (120, 120), (135, 135), (180, 180), (185, 185)]


def donors():
    rows = {}
    with (HERE / "donors.csv").open(encoding="utf-8-sig", newline="") as f:
        for r in csv.DictReader(f):
            key, kind = r["id"], r["kind"]
            if not key.strip() or key in rows:
                raise ValueError(f"Missing or duplicate donor ID {key!r}")
            if kind not in {"board", "carrier", "assembly", "case"}:
                raise ValueError(f"{key}: unknown kind {kind!r}")
            lengths = []
            for field in ("x_mm", "y_mm", "z_mm"):
                raw = r[field]
                if field == "z_mm" and raw == "":
                    lengths.append(None)
                    continue
                value = float(raw)
                if not math.isfinite(value) or value <= 0:
                    raise ValueError(f"{key}: invalid {field} {raw!r}")
                lengths.append(value)
            rows[key] = [key, r["model"], kind, *lengths, r["note"], r["source"]]
    cases = sum(row[2] == "case" for row in rows.values())
    if len(rows) != 46 or cases != 15:
        raise ValueError(f"Expected 31 non-cases and 15 cases, got {len(rows)-cases} and {cases}")
    return rows


def embedded(rows, sync):
    page = HERE / "Caddy-Lab.html"
    text = page.read_bytes().decode("utf-8")
    before, _, tail = text.partition(TAG)
    data, close, after = tail.partition("</script>")
    if text.count(TAG) != 1 or not close:
        raise ValueError(f"{page.name}: missing or ambiguous donor script")
    expected = list(rows.values())
    if sync:
        # A literal closing tag in a CSV field must never terminate the JSON script.
        encoded = json.dumps(expected, ensure_ascii=False, separators=(",", ":"))
        data = encoded.replace("<", "\\u003c")
        updated = before + TAG + data + close + after
        if text != updated:
            page.write_bytes(updated.encode("utf-8"))
    if json.loads(data) != expected or "<" in data:
        raise ValueError(f"{page.name}: donor data differs or is unsafe. Run study.py --sync")
    print(f"{page.name} matches donors.csv ({len(rows)} records).")


def report(rows):
    print("\nPlan only, 90-degree rotation allowed. Margin per edge. Counts are non-case / case.")
    margins = (0, 2, 3, 5)
    print(f"{'Window (mm)':<15}" + "".join(f"{m:>6} mm" for m in margins))
    for width, depth in WINDOWS:
        line = f"{width} x {depth}".ljust(15)
        for m in margins:
            counts = [0, 0]
            for _, _, kind, x, y, *_ in rows.values():
                if min(x, y) + 2*m <= width and max(x, y) + 2*m <= depth:
                    counts[kind == "case"] += 1
            line += f"{counts[0]:>6}/{counts[1]:<2}"
        print(line.rstrip())

    print("\nRear row in mm, 2 per outer edge, 6 between neighbors.")
    print("X across rear, * for Y across rear. Spare widths only. Connector access and height untested.")
    print(f"{'Layout':<26}{'Width':>9}{'Depth':>9}{'180 spare':>12}{'185 spare':>12}")
    for layout in ("pi5* x4*", "a6 pi5*", "air12 pi5*", "a9 pi5*", "nuc14 nuc14",
                   "pi5* x4* x5*", "pi5 x4", "mele* mele*"):
        parts = []
        for name in layout.split():
            x, y = rows[name.rstrip("*")][3:5]
            parts.append((y, x) if name.endswith("*") else (x, y))
        width = sum(w for w, d in parts) + 4 + 6*(len(parts)-1)
        depth = max(d for w, d in parts) + 4
        print(f"{layout:<26}{width:9.2f}{depth:9.2f}{180-width:12.2f}{185-width:12.2f}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sync", action="store_true", help="refresh the HTML donor JSON")
    args = parser.parse_args()
    try:
        rows = donors()
        embedded(rows, args.sync)
        report(rows)
    except (KeyError, OSError, TypeError, ValueError) as error:
        parser.error(str(error))
