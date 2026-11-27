from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field, field_validator


MT_DATE_FORMAT = "%m/%d/%Y %I:%M:%S %p"


def format_mt_datetime(value: datetime) -> str:
    return value.strftime(MT_DATE_FORMAT)


class Article(BaseModel):
    url: str
    title: str
    author: str = "william8510"
    date: datetime
    primary_category: str = ""
    tags: list[str] = Field(default_factory=list)
    body: str

    @field_validator("title", "author", "primary_category", mode="before")
    @classmethod
    def normalize_text(cls, value: object) -> str:
        return str(value or "").strip()
