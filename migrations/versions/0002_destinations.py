"""Create destinations and their translations."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "destinations",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("slug", sa.String(80, collation="C"), nullable=False),
        sa.Column("province_id", sa.Integer, sa.ForeignKey("provinces.id"), nullable=False),
        sa.Column("category", sa.String(20), nullable=False),
        sa.Column("latitude", sa.Float, nullable=False),
        sa.Column("longitude", sa.Float, nullable=False),
        sa.Column("source_url", sa.String(500), nullable=False),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.UniqueConstraint("slug", name="uq_destinations_slug"),
        sa.CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_destinations_latitude"),
        sa.CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_destinations_longitude"),
        sa.CheckConstraint(
            "category IN ('beach', 'nature', 'culture', 'adventure', 'gastronomy', 'historic')",
            name="ck_destinations_category",
        ),
    )
    op.create_index("ix_destinations_province_id", "destinations", ["province_id"])
    op.create_table(
        "destination_translations",
        sa.Column(
            "destination_id",
            sa.Integer,
            sa.ForeignKey("destinations.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("language", sa.String(2), primary_key=True),
        sa.Column("name", sa.String(120), nullable=False),
        sa.Column("summary", sa.String(500), nullable=False),
        sa.CheckConstraint("language IN ('en', 'pt')", name="ck_destination_translations_language"),
    )


def downgrade() -> None:
    op.drop_table("destination_translations")
    op.drop_table("destinations")
