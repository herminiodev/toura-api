from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Province(Base):
    __tablename__ = "provinces"

    id: Mapped[int] = mapped_column(primary_key=True)
    # Collation "C" keeps the order the same on every server.
    slug: Mapped[str] = mapped_column(String(60, collation="C"), unique=True)
    name: Mapped[str] = mapped_column(String(60), unique=True)
    capital: Mapped[str] = mapped_column(String(60))
