from pydantic import BaseModel, ConfigDict, Field


class ProvinceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    slug: str = Field(examples=["huila"])
    name: str = Field(examples=["Huíla"])
    capital: str = Field(examples=["Lubango"])


class ProvinceList(BaseModel):
    items: list[ProvinceOut]
    total: int = Field(description="Number of provinces that match the search")
