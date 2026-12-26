"""Text search that ignores case and accents, so "huila" finds "Huíla"."""

import unicodedata

from sqlalchemy import ColumnElement, func
from sqlalchemy.orm import InstrumentedAttribute


def contains(column: InstrumentedAttribute[str], text: str) -> ColumnElement[bool]:
    decomposed = unicodedata.normalize("NFKD", text)
    plain = "".join(char for char in decomposed if not unicodedata.combining(char))
    # autoescape: "%" and "_" typed by a person are text, not wildcards.
    return func.unaccent(column).icontains(plain, autoescape=True)
