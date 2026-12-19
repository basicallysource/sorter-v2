import uuid
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Index, Integer, String
from sqlalchemy.dialects.postgresql import UUID

from app.models import Base


def _now() -> datetime:
    return datetime.now(timezone.utc)


class PartImage(Base):
    """A picture of a part: one part, in one color or none, from one viewpoint,
    for one background theme, in one variant.

    `part_num` is the parts catalog's number (the key of parts.db's `parts`).
    The catalog lives in parts.db, not in this database, so the link is by
    value rather than a foreign key. `bricklink_item_no` is the BrickLink
    number the picture was sent with, when that differs.

    `color_id` is a BrickLink color id (the id space of `/api/public/colors`).
    `color_label` names a color the catalog has no id for, with `color_id`
    null; both null means the picture is color-neutral. `variant` is a free
    label that a
    set of pictures made the same way shares; Hive stores it and never
    interprets it. `view` names the viewpoint, with its angles when known.
    `theme` is the background the picture is made for (`light`, `dark`, or
    null for any).

    One picture per (part_num, color_id, color_label, variant, view, theme),
    nulls equal: writing the same picture again updates it in place."""

    __tablename__ = "part_images"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    part_num = Column(String, nullable=False)
    bricklink_item_no = Column(String, nullable=True)
    color_id = Column(Integer, nullable=True)
    color_label = Column(String, nullable=True)
    variant = Column(String, nullable=False)
    view = Column(String, nullable=True)
    azimuth_deg = Column(Float, nullable=True)
    elevation_deg = Column(Float, nullable=True)
    theme = Column(String, nullable=True)
    url = Column(String, nullable=False)
    width = Column(Integer, nullable=True)
    height = Column(Integer, nullable=True)
    created_at = Column(DateTime(timezone=True), nullable=False, default=_now)
    updated_at = Column(DateTime(timezone=True), nullable=False, default=_now, onupdate=_now)

    __table_args__ = (
        # The natural key; it also serves a part's pictures.
        Index(
            "uq_part_images_key",
            "part_num",
            "color_id",
            "color_label",
            "variant",
            "view",
            "theme",
            unique=True,
            postgresql_nulls_not_distinct=True,
        ),
        # Which parts have a picture in a variant.
        Index("ix_part_images_variant_part_num", "variant", "part_num"),
    )
