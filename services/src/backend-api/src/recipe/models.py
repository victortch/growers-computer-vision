import uuid
from sqlmodel import Field, SQLModel
from datetime import UTC, datetime
from pydantic import field_serializer, UUID4


class RecipeBase(SQLModel):
    """A base class for all recipe models."""

    creation_day: datetime
    wheat_bran_kg: float
    rice_bran_kg: float
    beer_yeast_kg: float
    ddgs_kg: float
    insect_feed_kg: float
    lignocellulose_kg: float
    corn_meal_kg: float
    molasse_kg: float
    mcp_kg: float
    complementary_mineral_feed: float
    water_l: float
    total_amount_mix: float
    purpose: str | None = None
    active: bool | None = True


class Recipe(RecipeBase, table=True):
    """A table definition overwriting key sample parameters and defining relationships."""

    recipe_id: UUID4 = Field(default_factory=uuid.uuid4, primary_key=True)
    variation_nb: int = Field(default=1, nullable=False)
    created_from: str = Field(default="", nullable=False)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC))


class RecipeUpdate(SQLModel):
    """An update object to be used as an update container with no required fields."""

    creation_day: datetime | None = None
    wheat_bran_kg: float | None = None
    rice_bran_kg: float | None = None
    beer_yeast_kg: float | None = None
    ddgs_kg: float | None = None
    insect_feed_kg: float | None = None
    lignocellulose_kg: float | None = None
    corn_meal_kg: float | None = None
    molasse_kg: float | None = None
    mcp_kg: float | None = None
    complementary_mineral_feed: float | None = None
    water_l: float | None = None
    total_amount_mix: float | None = None
    active: bool | None = None


class RecipeRead(RecipeBase):
    """A DTO for reading a single recipe."""

    recipe_id: UUID4
    variation_nb: int
    created_from: str
    created_at: datetime
    updated_at: datetime

    @field_serializer("creation_day", "created_at", "updated_at")
    def serialize_created_at(self, date_field: datetime) -> str:
        """Serializes a date into a formatted string.

        :param date_field: The date to serialize.
        :return: A string with date in the format %Y-%m-%d
        """
        return date_field.strftime("%Y-%m-%d")

class RecipeReadMany(SQLModel):
    """A container to return many recipes with pagination."""

    data: list[RecipeRead]
    count: int
    page: int
    size: int
    has_next: bool


class RecipeCreateResponse(SQLModel):
    """A response container for returning a single recipe."""

    recipe_id: UUID4