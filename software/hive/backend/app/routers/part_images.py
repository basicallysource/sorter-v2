"""Pictures of parts, beside the parts catalog.

Reads are on the service-to-service surface (`/api/public`, an admin-owned,
unconstrained `hv_*` key with `images:read`), the same credential model as
`routers/public_catalog.py`. Each answers with empty lists when there are no
pictures. The bulk write is admin-only (`images:write`). The guide:
agent-docs/part-images.md.
"""

from __future__ import annotations

from typing import Any

from fastapi import APIRouter, Body, Depends, Query
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from app.deps import (
    API_KEY_SCOPE_IMAGES_READ,
    API_KEY_SCOPE_IMAGES_WRITE,
    get_db,
    require_api_key_scopes,
    require_public_scope,
    require_role_flex,
    verify_csrf,
)
from app.errors import APIError
from app.models.user import User
from app.services import part_images as images
from app.services.profile_catalog import get_profile_catalog_service

router = APIRouter(prefix="/api/public", tags=["public-part-images"])
admin_router = APIRouter(prefix="/api/admin", tags=["admin"])

require_images_key = require_public_scope(API_KEY_SCOPE_IMAGES_READ)

# Pictures one write may carry; more go in several writes.
MAX_WRITE = 5000
# A page of pictures, or of parts without one.
MAX_PAGE = 500
# A page of a category's parts, each with all its pictures (tens per part).
MAX_PARTS_PAGE = 100


def _category_or_404(catalog, category_id: int) -> dict[str, Any]:
    category = catalog.category(category_id)
    if category is None:
        raise APIError(404, f"No part category {category_id}", "CATEGORY_NOT_FOUND")
    return category


@router.get("/part-images", dependencies=[Depends(require_images_key)])
def list_part_images(
    part_num: str | None = None,
    category_id: int | None = None,
    variant: str | None = None,
    theme: str | None = None,
    color_id: int | None = None,
    color_label: str | None = None,
    limit: int = Query(default=100, ge=1, le=MAX_PAGE),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """Pictures, filtered by part (catalog or BrickLink number), category,
    variant, theme, BrickLink color or color label, a page at a time, with
    the total."""
    catalog = get_profile_catalog_service()
    filters = {"variant": variant, "theme": theme, "color_id": color_id, "color_label": color_label}
    if part_num is not None or category_id is not None:
        if category_id is not None:
            _category_or_404(catalog, category_id)
            # Only the category's parts that have a picture, so the lookup
            # below is as long as what it finds, not as the category.
            wanted = {p["part_num"] for p in catalog.list_parts(category_id)}
            wanted &= images.parts_with_images(db, **filters)
        if part_num is not None:
            _summary, numbers = images.part_numbers(catalog, part_num)
            wanted = numbers if category_id is None else wanted & numbers
        rows = images.images_for_parts(db, wanted, **filters)
        total, rows = len(rows), rows[offset : offset + limit]
    else:
        total, rows = images.list_images(db, **filters, limit=limit, offset=offset)
    names = images.color_names(catalog)
    return {"total": total, "offset": offset, "limit": limit, "images": [images.serialize(r, names) for r in rows]}


@router.get("/part-images/variants", dependencies=[Depends(require_images_key)])
def list_part_image_variants(db: Session = Depends(get_db)):
    """Every variant, with how many pictures and parts it has."""
    return {"variants": images.list_variants(db)}


@router.get("/part-images/gaps", dependencies=[Depends(require_images_key)])
def list_part_image_gaps(
    variant: str,
    category_id: int | None = None,
    theme: str | None = None,
    limit: int = Query(default=100, ge=1, le=MAX_PAGE),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """The parts with no picture in `variant` (and `theme`, when given), in
    one category or in the whole catalog, by part number."""
    catalog = get_profile_catalog_service()
    category = _category_or_404(catalog, category_id) if category_id is not None else None
    parts = catalog.list_parts(category_id)
    pictured = images.parts_with_images(db, variant=variant, theme=theme, color_id=None)
    missing = [p for p in parts if p["part_num"] not in pictured]
    return {
        "variant": variant,
        "theme": theme,
        "category": category,
        "parts_total": len(parts),
        "parts_with_images": len(parts) - len(missing),
        "parts_without_images": len(missing),
        "offset": offset,
        "limit": limit,
        "parts": missing[offset : offset + limit],
    }


@router.get("/parts/{part_num}/images", dependencies=[Depends(require_images_key)])
def get_part_images(
    part_num: str,
    variant: str | None = None,
    theme: str | None = None,
    color_id: int | None = None,
    db: Session = Depends(get_db),
):
    """One part's pictures (catalog or BrickLink number). An empty list when it
    has none; 404 when the catalog does not know the part and Hive has no
    picture of it."""
    catalog = get_profile_catalog_service()
    summary, numbers = images.part_numbers(catalog, part_num)
    rows = images.images_for_parts(db, numbers, variant=variant, theme=theme, color_id=color_id)
    if summary is None and not rows:
        raise APIError(404, f"No catalog entry for {part_num}", "PART_NOT_FOUND")
    names = images.color_names(catalog)
    return {
        "part_num": summary["part_num"] if summary else part_num,
        "name": summary["name"] if summary else None,
        "images": [images.serialize(r, names) for r in rows],
    }


@router.get("/categories/{category_id}/images", dependencies=[Depends(require_images_key)])
def get_category_images(
    category_id: int,
    variant: str | None = None,
    theme: str | None = None,
    color_id: int | None = None,
    limit: int = Query(default=25, ge=1, le=MAX_PARTS_PAGE),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    """The category's parts that have pictures, one entry each with its
    pictures, `limit` parts a page; and how many of its parts have any."""
    catalog = get_profile_catalog_service()
    category = _category_or_404(catalog, category_id)
    parts = catalog.list_parts(category_id)
    pictured = images.parts_with_images(db, variant=variant, theme=theme, color_id=color_id)
    with_images = [p for p in parts if p["part_num"] in pictured]
    page = with_images[offset : offset + limit]
    rows = images.images_for_parts(
        db, [p["part_num"] for p in page], variant=variant, theme=theme, color_id=color_id
    )
    names = images.color_names(catalog)
    by_part: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        by_part.setdefault(row.part_num, []).append(images.serialize(row, names))
    return {
        "category": category,
        "parts_in_category": len(parts),
        "parts_with_images": len(with_images),
        "offset": offset,
        "limit": limit,
        "parts": [{**p, "images": by_part.get(p["part_num"], [])} for p in page],
    }


class PartImageIn(BaseModel):
    part_num: str = Field(min_length=1, max_length=64)
    bricklink_item_no: str | None = Field(default=None, max_length=64)
    color_id: int | None = None
    # A color the catalog has no id for, by name; leave color_id null.
    color_label: str | None = Field(default=None, min_length=1, max_length=100)
    variant: str = Field(min_length=1, max_length=100)
    view: str | None = Field(default=None, max_length=100)
    azimuth_deg: float | None = None
    elevation_deg: float | None = None
    theme: str | None = Field(default=None, pattern="^(light|dark)$")
    url: str = Field(min_length=1, max_length=2000, pattern="^https?://")
    width: int | None = Field(default=None, ge=1)
    height: int | None = Field(default=None, ge=1)


class PartImagesWrite(BaseModel):
    images: list[PartImageIn] = Field(min_length=1, max_length=MAX_WRITE)


@admin_router.post("/part-images")
def write_part_images(
    payload: PartImagesWrite = Body(...),
    dry_run: bool = False,
    db: Session = Depends(get_db),
    _admin: User = Depends(require_role_flex("admin")),
    _scope_guard: User = Depends(require_api_key_scopes(API_KEY_SCOPE_IMAGES_WRITE)),
    _csrf: None = Depends(verify_csrf),
):
    """Create or update pictures by (part, color, color label, variant, view,
    theme).
    Writing the same pictures again changes nothing. Never deletes."""
    return images.write_images(
        db,
        get_profile_catalog_service(),
        [image.model_dump() for image in payload.images],
        dry_run=dry_run,
    )
