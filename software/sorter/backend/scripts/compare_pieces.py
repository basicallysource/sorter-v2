#!/usr/bin/env python3
"""Compare one colour sort with one BrickLink parts list, offline.

In Records > Runs click the piece count of one run or one lot. Export CSV
from Pieces with Any status and no other filters. Supply that count as --total.
The CSV has the original guesses. For reviewed lots use --lot-parts on a
local copy of the lot window's /api/lots/{id}/parts JSON instead.

Inventory columns are BLItemNo,BLColorId,Qty as in Hive's BrickLink import.
Use one version, parts only, with any desired spares already included.
No conversion of Rebrickable numbers, printed parts or wildcard colours.
"""
# basically Sorter software terms apply. See licenses/MIT-COMMONS-CLAUSE.txt.

import argparse
import csv
import io
import json
import re
from collections import Counter
from pathlib import Path

PIECES = set("""uuid run_id seen_at recorded_at classification_status part_id part_name
color_id color_name category_id mold_confidence color_confidence bin_x bin_y bin_z
dead preview_url est_value""".split())
REQUIRED = {"blitemno", "blcolorid", "qty"}
OPTIONAL = {"colorname", "partname", "elementid", "ldrawid", "ldrawcolorid", "colorcategory", "weight"}


def read(path):
    if not path.is_file() or path.stat().st_size > 32 * 1024 * 1024:
        raise ValueError("Use a local file up to 32 MiB for one set.")
    return path.read_bytes().decode("utf-8-sig")


def rows(path, required, optional, label):
    reader = csv.reader(io.StringIO(read(path), newline=""), strict=True)
    fields = [h.strip().lower() for h in next(reader, [])]
    columns = set(fields)
    if len(columns) != len(fields) or not required <= columns <= required | optional:
        raise ValueError(f"Check {label} headers. Use unmodified Pieces and one BLItemNo,BLColorId,Qty parts list.")
    for number, values in enumerate(reader, 2):
        if len(values) != len(fields):
            raise ValueError(f"{label} row {number} has the wrong number of columns.")
        yield number, dict(zip(fields, values))


def exact(part, colour):
    """Only accept literal IDs we can safely show. No catalog validation."""
    return (
        isinstance(part, str)
        and re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9._-]{0,79}", part) is not None
        and part.lower() not in {"unknown", "unknown_part", "none", "null", "any", "any_color",
                                 "any_part", "not_found", "0", "na"}
        and isinstance(colour, str)
        and re.fullmatch(r"[1-9][0-9]{0,8}", colour) is not None
        and colour != "9999"
    )


def remember(names, colour, name, where):
    # Names can disprove a join. Never use them to create one.
    name = " ".join(name.split())
    if not name:
        return
    if name.casefold() in {"unknown", "any color", "no color", "(not applicable)"} or name.startswith("["):
        raise ValueError(f"{where} has a placeholder colour label. Check the source.")
    if names.setdefault(colour, name).casefold() != name.casefold():
        raise ValueError(f"{where} has a conflicting colour name. Verify both BrickLink IDs and labels.")


def inventory(path, names):
    needed = Counter()
    for n, row in rows(path, REQUIRED, OPTIONAL, "inventory"):
        part, colour, qty = row["blitemno"], row["blcolorid"], row["qty"]
        if not exact(part, colour) or not re.fullmatch(r"[1-9][0-9]{0,8}", qty):
            raise ValueError(f"Inventory row {n} needs exact BrickLink IDs and a positive whole Qty.")
        remember(names, colour, row.get("colorname", ""), f"Inventory row {n}")
        needed[part, colour] += int(qty)
    if not needed:
        raise ValueError("Empty inventory.")
    return needed


def pieces(path, total, across_restarts, names):
    seen, processes = set(), set()
    found, skipped = Counter(), Counter()
    unbinned = 0
    review = []
    for n, row in rows(path, PIECES, set(), "Pieces"):
        uid = row["uuid"].strip().lower()
        if not uid or uid in seen:
            raise ValueError(f"Missing or duplicate piece UUID at row {n}. Export once.")
        seen.add(uid)
        processes.add(row["run_id"])
        if row["dead"] not in ("0", "1"):
            raise ValueError(f"Invalid dead flag at row {n}.")
        part, colour = row["part_id"], row["color_id"]
        if row["dead"] == "1":
            skipped["timed out"] += 1
        elif row["classification_status"] != "classified":
            skipped["not classified"] += 1
        elif not exact(part, colour):
            skipped["unknown or unsupported ID"] += 1
        else:
            remember(names, colour, row["color_name"], f"Pieces row {n}")
            found[part, colour] += 1
            if all(row[k] for k in ("bin_x", "bin_y", "bin_z")):
                continue
            unbinned += 1
        if len(review) < 8:
            review.append(str(n))
    if len(seen) != total:
        raise ValueError(f"Pieces has {len(seen)} rows. Check the run or lot, filters and retention against --total.")
    if len(processes) > 1 and not across_restarts:
        raise ValueError("Multiple backend processes. Verify one filtered export before using --across-restarts.")
    note = "Pieces CSV shows original predictions. Check corrections and repeat passes separately."
    if len(processes) > 1:
        note += f" Combined {len(processes)} backend processes."
    if "" in processes:
        note += " Process ID absent on some rows."
    if unbinned:
        note += f" Counted {unbinned} without a full bin address."
    if review:
        note += "\nCheck CSV records " + ", ".join(review) + " (header is 1, first eight shown)."
    return found, skipped, note


def distinct_keys(items):
    result = dict(items)
    if len(result) != len(items):
        raise ValueError("Repeated key in lot JSON.")
    return result


def lot_parts(path, total):
    # sorting_runs.lotParts applies corrections and omits parts marked wrong.
    # A count in a non-adding run is a pass, not another observation.
    data = json.loads(read(path), object_pairs_hook=distinct_keys)
    runs, parts = data["runs"], data["parts"]
    if not isinstance(runs, list) or not isinstance(parts, list) or not parts:
        raise ValueError("Expected a nonempty lot parts response.")
    adds = {}
    for run in runs:
        key, flag = run["id"], run["adds_to_lot"]
        if not isinstance(key, str) or not key or key in adds or type(flag) is not bool:
            raise ValueError("Invalid or duplicate lot run.")
        adds[key] = flag
    if not any(adds.values()):
        raise ValueError("No runs add to this lot.")
    found, skipped, seen = Counter(), Counter(), set()
    for part in parts:
        # color_name may still be the model's original name after correction.
        pair = part["part_id"], part["color_id"]
        counts, qty = part["counts"], part["in_lot"]
        if pair in seen or not isinstance(counts, dict) or not counts or type(qty) is not int:
            raise ValueError("Duplicate pair or invalid lot quantity.")
        seen.add(pair)
        if any(k not in adds or type(v) is not int or v <= 0 for k, v in counts.items()):
            raise ValueError("Invalid count or unlisted run.")
        if qty != sum(v for k, v in counts.items() if adds[k]):
            raise ValueError("Lot total disagrees with its adding runs.")
        if not qty:
            continue
        if exact(*pair):
            found[pair] = qty
        else:
            skipped["unknown or unsupported ID"] += qty
    gap = total - sum(found.values()) - sum(skipped.values())
    if gap < 0:
        raise ValueError("Lot quantities exceed --total.")
    if gap:
        skipped["absent from lot parts. Check parts marked wrong, unidentified pieces and scope."] += gap
    return found, skipped, "Lot counts include colour corrections and exclude passes that do not add pieces."


def report(needed, found, skipped, note, names):
    unknown = sum(skipped.values())
    matched = sum((needed & found).values())
    missing, extra = needed - found, found - needed
    over = sum(q for k, q in extra.items() if k in needed)
    outside = sum(extra.values()) - over
    print(note)
    print("Assumes matching BrickLink IDs. Counts cannot verify physical contents.")
    print(f"Needed {sum(needed.values())}  Counted {sum(found.values())}  Matched {matched}  Unresolved {unknown}")
    for reason, qty in skipped.items():
        print(f"  {qty} {reason}")
    print(f"Missing {sum(missing.values())}  Extra {over + outside}  (over {over}, unlisted {outside})")
    if unknown:
        print("Provisional. Recheck unresolved pieces before using the differences.")
    if not missing and not extra:
        print("No differences among counted pairs.")
    for pair in sorted(missing.keys() | extra.keys(), key=lambda k: (int(k[1]), k[0])):
        part, colour = pair
        name = names.get(colour, "")
        label = f" ({name})" if re.fullmatch(r"[A-Za-z][A-Za-z0-9 .'-]{0,49}", name) else ""
        kind = "MISSING" if pair in missing else "OVER" if pair in needed else "UNLISTED"
        print(f"Colour {colour}{label}  part {part}  need {needed[pair]}  counted {found[pair]}"
              f"  {kind} {missing[pair] + extra[pair]}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                     allow_abbrev=False)
    parser.add_argument("observations", type=Path, help="Pieces CSV or, with --lot-parts, saved lot JSON")
    parser.add_argument("inventory", type=Path, help="BrickLink parts CSV")
    parser.add_argument("--total", type=int, required=True, help="piece count shown in Records > Runs")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--across-restarts", action="store_true", help="one scoped Pieces export spans backend processes")
    mode.add_argument("--lot-parts", action="store_true", help="use the lot's corrected counts instead of Pieces")
    args = parser.parse_args(argv)
    if args.total <= 0:
        parser.error("Select a nonempty run or lot.")
    names = {}
    try:
        needed = inventory(args.inventory, names)
        if args.lot_parts:
            result = lot_parts(args.observations, args.total)
        else:
            result = pieces(args.observations, args.total, args.across_restarts, names)
        if len({name.casefold() for name in names.values()}) != len(names):
            raise ValueError("One colour name has several IDs. Check BrickLink versus Rebrickable.")
    except (OSError, csv.Error, UnicodeError, KeyError, TypeError, RecursionError, json.JSONDecodeError):
        parser.error("Check local UTF-8 files, quoting and the selected export format.")
    except ValueError as exc:
        parser.error(str(exc))
    report(needed, *result, names)


if __name__ == "__main__":
    main()
