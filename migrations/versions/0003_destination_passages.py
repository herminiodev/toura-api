"""Create the passages that describe a destination, each with its source."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "destination_passages",
        sa.Column(
            "destination_id",
            sa.Integer,
            sa.ForeignKey("destinations.id", ondelete="CASCADE"),
            primary_key=True,
        ),
        sa.Column("topic", sa.String(20), primary_key=True),
        sa.Column("language", sa.String(2), primary_key=True),
        sa.Column("text", sa.String(1000), nullable=False),
        sa.Column("source_url", sa.String(500), nullable=False),
        sa.CheckConstraint(
            "topic IN ('history', 'nature', 'culture', 'highlights', 'climate', 'access')",
            name="ck_destination_passages_topic",
        ),
        sa.CheckConstraint("language IN ('en', 'pt')", name="ck_destination_passages_language"),
        sa.CheckConstraint("text ~ '[^[:space:]]'", name="ck_destination_passages_text"),
        sa.CheckConstraint(
            "source_url ~ '^https?://[^[:space:]]+$'", name="ck_destination_passages_source_url"
        ),
    )


def downgrade() -> None:
    op.drop_table("destination_passages")
