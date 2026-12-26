"""Create provinces and load the 21 provinces of Law 14/24."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None

PROVINCES = [
    ("bengo", "Bengo", "Caxito"),
    ("benguela", "Benguela", "Benguela"),
    ("bie", "Bié", "Cuíto"),
    ("cabinda", "Cabinda", "Cabinda"),
    ("cuando", "Cuando", "Mavinga"),
    ("cuanza-norte", "Cuanza Norte", "N'dalatando"),
    ("cuanza-sul", "Cuanza Sul", "Sumbe"),
    ("cubango", "Cubango", "Menongue"),
    ("cunene", "Cunene", "Ondjiva"),
    ("huambo", "Huambo", "Huambo"),
    ("huila", "Huíla", "Lubango"),
    ("icolo-e-bengo", "Icolo e Bengo", "Catete"),
    ("luanda", "Luanda", "Luanda"),
    ("lunda-norte", "Lunda Norte", "Dundo"),
    ("lunda-sul", "Lunda Sul", "Saurimo"),
    ("malanje", "Malanje", "Malanje"),
    ("moxico", "Moxico", "Luena"),
    ("moxico-leste", "Moxico Leste", "Cazombo"),
    ("namibe", "Namibe", "Moçâmedes"),
    ("uige", "Uíge", "Uíge"),
    ("zaire", "Zaire", "M'banza-Kongo"),
]


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS unaccent")
    table = op.create_table(
        "provinces",
        sa.Column("id", sa.Integer, primary_key=True),
        sa.Column("slug", sa.String(60, collation="C"), nullable=False, unique=True),
        sa.Column("name", sa.String(60), nullable=False, unique=True),
        sa.Column("capital", sa.String(60), nullable=False),
    )
    op.bulk_insert(
        table,
        [{"slug": slug, "name": name, "capital": capital} for slug, name, capital in PROVINCES],
    )


def downgrade() -> None:
    op.drop_table("provinces")
    op.execute("DROP EXTENSION IF EXISTS unaccent")
