"""Pictures of parts

Revision ID: 73c370bb5d4d
Revises: 4d6f8b0c2e35
Create Date: 2026-12-18

- part_images: pictures of parts (part, color or none, variant, viewpoint,
  theme, URL, size), one per (part_num, color_id, color_label, variant, view,
  theme) with nulls equal, so writing the same picture again updates it in place. Linked
  to the parts catalog by part number. Starts empty
  (agent-docs/part-images.md).
"""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision = "73c370bb5d4d"
down_revision = "4d6f8b0c2e35"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "part_images",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("part_num", sa.String(), nullable=False),
        sa.Column("bricklink_item_no", sa.String(), nullable=True),
        sa.Column("color_id", sa.Integer(), nullable=True),
        sa.Column("color_label", sa.String(), nullable=True),
        sa.Column("variant", sa.String(), nullable=False),
        sa.Column("view", sa.String(), nullable=True),
        sa.Column("azimuth_deg", sa.Float(), nullable=True),
        sa.Column("elevation_deg", sa.Float(), nullable=True),
        sa.Column("theme", sa.String(), nullable=True),
        sa.Column("url", sa.String(), nullable=False),
        sa.Column("width", sa.Integer(), nullable=True),
        sa.Column("height", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index(
        "uq_part_images_key",
        "part_images",
        ["part_num", "color_id", "color_label", "variant", "view", "theme"],
        unique=True,
        postgresql_nulls_not_distinct=True,
    )
    op.create_index("ix_part_images_variant_part_num", "part_images", ["variant", "part_num"])


def downgrade() -> None:
    op.drop_index("ix_part_images_variant_part_num", table_name="part_images")
    op.drop_index("uq_part_images_key", table_name="part_images")
    op.drop_table("part_images")
