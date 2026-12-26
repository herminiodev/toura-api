from typing import Annotated

from pydantic import BaseModel, ConfigDict, Field, HttpUrl, StringConstraints

from app.core.params import NO_NUL, SLUG
from app.destinations.models import Category


class ProvinceRef(BaseModel):
    slug: str = Field(examples=["malanje"])
    name: str = Field(examples=["Malanje"])


class DestinationOut(BaseModel):
    slug: str = Field(examples=["kalandula-falls"])
    name: str = Field(examples=["Kalandula Falls"])
    summary: str
    category: Category
    province: ProvinceRef
    latitude: float = Field(examples=[-9.0758])
    longitude: float = Field(examples=[16.0033])
    source_url: str = Field(description="Where the facts come from")


class DestinationList(BaseModel):
    items: list[DestinationOut]
    total: int = Field(description="Number of destinations that match the filters")


class TranslationIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=120, pattern=NO_NUL),
    ]
    summary: Annotated[
        str,
        StringConstraints(strip_whitespace=True, min_length=1, max_length=500, pattern=NO_NUL),
    ]


class TranslationsIn(BaseModel):
    """Both languages are required, so no page is ever half translated."""

    model_config = ConfigDict(extra="forbid")

    en: TranslationIn
    pt: TranslationIn


class DestinationIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    slug: Annotated[str, StringConstraints(max_length=80, pattern=SLUG)]
    province: Annotated[str, StringConstraints(max_length=60, pattern=SLUG)]
    category: Category
    latitude: float = Field(ge=-90, le=90, allow_inf_nan=False)
    longitude: float = Field(ge=-180, le=180, allow_inf_nan=False)
    source_url: Annotated[HttpUrl, Field(max_length=500)]
    translations: TranslationsIn


PassageText = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=1000, pattern=NO_NUL)
]


class PassageIn(BaseModel):
    """The same facts in both languages, from one source."""

    model_config = ConfigDict(extra="forbid")

    source_url: Annotated[HttpUrl, Field(max_length=500)]
    en: PassageText
    pt: PassageText
