from datetime import datetime
from enum import StrEnum

from sqlalchemy import CheckConstraint, DateTime, ForeignKey, String, UniqueConstraint, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base
from app.provinces.models import Province


class Category(StrEnum):
    BEACH = "beach"
    NATURE = "nature"
    CULTURE = "culture"
    ADVENTURE = "adventure"
    GASTRONOMY = "gastronomy"
    HISTORIC = "historic"


class Destination(Base):
    __tablename__ = "destinations"
    __table_args__ = (
        UniqueConstraint("slug", name="uq_destinations_slug"),
        CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_destinations_latitude"),
        CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_destinations_longitude"),
        CheckConstraint(
            "category IN ('beach', 'nature', 'culture', 'adventure', 'gastronomy', 'historic')",
            name="ck_destinations_category",
        ),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    slug: Mapped[str] = mapped_column(String(80, collation="C"))
    province_id: Mapped[int] = mapped_column(ForeignKey("provinces.id"), index=True)
    category: Mapped[str] = mapped_column(String(20))
    latitude: Mapped[float]
    longitude: Mapped[float]
    source_url: Mapped[str] = mapped_column(String(500))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now())

    # raise: a forgotten join fails in the tests instead of running one query per row.
    province: Mapped[Province] = relationship(lazy="raise")
    translations: Mapped[list["DestinationTranslation"]] = relationship(lazy="raise")


class DestinationTranslation(Base):
    __tablename__ = "destination_translations"
    __table_args__ = (
        CheckConstraint("language IN ('en', 'pt')", name="ck_destination_translations_language"),
    )

    destination_id: Mapped[int] = mapped_column(
        ForeignKey("destinations.id", ondelete="CASCADE"), primary_key=True
    )
    language: Mapped[str] = mapped_column(String(2), primary_key=True)
    name: Mapped[str] = mapped_column(String(120))
    summary: Mapped[str] = mapped_column(String(500))
