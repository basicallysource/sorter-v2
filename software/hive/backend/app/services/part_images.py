"""Pictures of parts: the bulk write and the reads (agent-docs/part-images.md)."""

from __future__ import annotations

from typing import Any, Iterable

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.part_image import PartImage

# How many skipped pictures and unknown part numbers a write names, beside
# their counts.
_REPORT_CAP = 200
# SQLite (the tests) refuses statements with too many bound values.
_IN_CHUNK = 900

_WRITTEN = (
    "bricklink_item_no",
    "azimuth_deg",
    "elevation_deg",
    "url",
    "width",
    "height",
)


def _chunks(items: list[Any], size: int = _IN_CHUNK) -> Iterable[list[Any]]:
    for start in range(0, len(items), size):
        yield items[start : start + size]


_KEY = ("part_num", "color_id", "color_label", "variant", "view", "theme")


def _row_key(image: PartImage) -> tuple:
    return tuple(getattr(image, column) for column in _KEY)


def write_images(db: Session, catalog, images: list[dict[str, Any]], *, dry_run: bool = False) -> dict[str, Any]:
    """Create or update pictures by their natural key; never delete.

    A part number may be the catalog's or a BrickLink number, and is stored as
    the catalog's (as `/api/public/parts/{part_num}` resolves it). One the
    catalog does not know is kept as given and named in `unknown_parts`.
    The same key twice in one write: the second is skipped. With `dry_run`
    nothing is kept.
    """
    counts = {"created": 0, "updated": 0, "unchanged": 0, "skipped": 0}
    skipped: list[dict[str, Any]] = []
    unknown: set[str] = set()

    prepared: list[tuple[tuple, dict[str, Any]]] = []
    for image in images:
        given = image["part_num"]
        summary = catalog.part_summary(given)
        part_num = summary["part_num"] if summary else given
        if summary is None:
            unknown.add(given)
        bricklink = image.get("bricklink_item_no")
        if bricklink is None and part_num != given:
            bricklink = given
        values = {**{k: image.get(k) for k in _WRITTEN}, "bricklink_item_no": bricklink}
        key = (part_num, *(image.get(column) for column in _KEY[1:]))
        prepared.append((key, values))

    existing: dict[tuple, PartImage] = {}
    for chunk in _chunks(sorted({key[0] for key, _ in prepared})):
        for row in db.query(PartImage).filter(PartImage.part_num.in_(chunk)):
            existing[_row_key(row)] = row

    seen: set[tuple] = set()
    for key, values in prepared:
        if key in seen:
            counts["skipped"] += 1
            if len(skipped) < _REPORT_CAP:
                skipped.append({"key": dict(zip(_KEY, key)),
                                "reason": "the same picture twice in one write"})
            continue
        seen.add(key)
        row = existing.get(key)
        if row is None:
            db.add(PartImage(**dict(zip(_KEY, key)), **values))
            counts["created"] += 1
            continue
        changed = False
        for column, value in values.items():
            if getattr(row, column) != value:
                setattr(row, column, value)
                changed = True
        counts["updated" if changed else "unchanged"] += 1

    if dry_run:
        db.rollback()
    else:
        db.commit()
    return {
        "dry_run": dry_run,
        **counts,
        "skipped_images": skipped,
        "unknown_parts": sorted(unknown)[:_REPORT_CAP],
    }


# --- reads -----------------------------------------------------------------


def part_numbers(catalog, part_num: str) -> tuple[dict[str, Any] | None, set[str]]:
    """The catalog's summary of a part (or None), and the numbers its pictures
    may be under: the one asked for and the catalog's."""
    summary = catalog.part_summary(part_num)
    return summary, ({part_num, summary["part_num"]} if summary else {part_num})


def color_names(catalog) -> dict[int, str]:
    """BrickLink color id -> name, for one response."""
    return {c["id"]: c["name"] for c in catalog.list_bricklink_colors()}


def serialize(image: PartImage, names: dict[int, str]) -> dict[str, Any]:
    return {
        "part_num": image.part_num,
        "bricklink_item_no": image.bricklink_item_no,
        "color_id": image.color_id,
        "color_name": names.get(image.color_id) if image.color_id is not None else None,
        "color_label": image.color_label,
        "variant": image.variant,
        "view": image.view,
        "azimuth_deg": image.azimuth_deg,
        "elevation_deg": image.elevation_deg,
        "theme": image.theme,
        "url": image.url,
        "width": image.width,
        "height": image.height,
        "updated_at": image.updated_at.isoformat() if image.updated_at else None,
    }


def _filtered(query, *, variant: str | None, theme: str | None, color_id: int | None, color_label: str | None = None):
    if color_label is not None:
        query = query.filter(PartImage.color_label == color_label)
    if variant is not None:
        query = query.filter(PartImage.variant == variant)
    if theme is not None:
        query = query.filter(PartImage.theme == theme)
    if color_id is not None:
        query = query.filter(PartImage.color_id == color_id)
    return query


# Pictures come back in the natural key's order, so a page of the plain list
# is a walk of uq_part_images_key (nulls last, as Postgres sorts them).
def _order_key(image: PartImage) -> tuple:
    return (
        image.part_num,
        image.color_id is None,
        image.color_id or 0,
        image.color_label is None,
        image.color_label or "",
        image.variant,
        image.view is None,
        image.view or "",
        image.theme is None,
        image.theme or "",
    )


def images_for_parts(
    db: Session,
    part_nums: Iterable[str],
    *,
    variant: str | None,
    theme: str | None,
    color_id: int | None,
    color_label: str | None = None,
) -> list[PartImage]:
    out: list[PartImage] = []
    for chunk in _chunks(sorted(set(part_nums))):
        query = db.query(PartImage).filter(PartImage.part_num.in_(chunk))
        out.extend(
            _filtered(query, variant=variant, theme=theme, color_id=color_id, color_label=color_label).all()
        )
    out.sort(key=_order_key)
    return out


def parts_with_images(
    db: Session, *, variant: str | None, theme: str | None, color_id: int | None, color_label: str | None = None
) -> set[str]:
    query = _filtered(
        db.query(PartImage.part_num), variant=variant, theme=theme, color_id=color_id, color_label=color_label
    ).distinct()
    return {part_num for (part_num,) in query}


def list_images(
    db: Session,
    *,
    variant: str | None,
    theme: str | None,
    color_id: int | None,
    color_label: str | None = None,
    limit: int,
    offset: int,
) -> tuple[int, list[PartImage]]:
    query = _filtered(db.query(PartImage), variant=variant, theme=theme, color_id=color_id, color_label=color_label)
    total = query.count()
    rows = (
        query.order_by(
            PartImage.part_num,
            PartImage.color_id,
            PartImage.color_label,
            PartImage.variant,
            PartImage.view,
            PartImage.theme,
        )
        .offset(offset)
        .limit(limit)
        .all()
    )
    return total, rows


def list_variants(db: Session) -> list[dict[str, Any]]:
    rows = (
        db.query(PartImage.variant, func.count(), func.count(func.distinct(PartImage.part_num)))
        .group_by(PartImage.variant)
        .order_by(PartImage.variant)
        .all()
    )
    return [{"variant": variant, "images": images, "parts": parts} for variant, images, parts in rows]
