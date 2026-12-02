from pydantic import BaseModel, Field


class Proverb(BaseModel):
    id: int = Field(examples=[1])
    turkish: str = Field(examples=["Damlaya damlaya göl olur."])
    literal: str = Field(description="Word-for-word English translation.", examples=["Drop by drop, a lake is formed."])
    english_equivalent: str | None = Field(
        description="An English proverb with the same meaning, if one exists.",
        examples=["Little drops make an ocean."],
    )
    meaning: str = Field(examples=["Small efforts or savings add up to something large over time."])
    tags: list[str] = Field(examples=[["patience", "money"]])


class ProverbPage(BaseModel):
    total: int
    limit: int
    offset: int
    items: list[Proverb]


class TagCount(BaseModel):
    tag: str
    count: int
