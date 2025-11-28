"""Contains models and DTOs for Samples."""

import uuid
from datetime import UTC, datetime
from enum import StrEnum, auto

from pydantic import UUID4, EmailStr, field_serializer
from sqlalchemy import JSON, Column
from sqlmodel import Field, Relationship, SQLModel

from stats.models import Reading

# Sample Models
class CrateCategory(StrEnum):
    """An enum holding categories for smartlab crates analyzed."""

    MULTIFLY = auto()
    AIRBNB = auto()
    AFTER_SUSPENSION = auto()
    SELECTED = auto()

class SampleDashboardBase(SQLModel):
    current_month_total: Reading | None = Reading()
    today_total: Reading | None = Reading()
    monthly_percent_change_total: float | None = 0

class SampleBase(SQLModel):
    """A base class for all sample models."""

    crate_date: datetime
    crate_id: str
    valid: bool | None = True
    taken_by: EmailStr | None = None
    category: CrateCategory
    crate_weight: float
    sample_weight_twenty_larvae: float
    larvae_dm_percent: float | None
    larvae_moisture_percent: float | None
    frass_dm_percent: float | None
    frass_moisture_percent: float | None
    ph: float | None
    larvae_count: int | None = None
    ai_larvae_count: int | None = None
    avg_ai_larvae_count: int | None = None
    avg_ai_weight: float | None = None


class Sample(SampleBase, table=True):
    """A table definition overwriting key sample parameters and defining relationships."""

    id: UUID4 = Field(default_factory=uuid.uuid4, primary_key=True)
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC), nullable=False)
    updated_at: datetime = Field(default_factory=lambda: datetime.now(UTC), nullable=False)
    images: list["SampleImage"] = Relationship(back_populates="sample")
    category: CrateCategory


class SampleCreate(SQLModel):
    """A creation object to be used in requests."""

    crate_date: datetime
    crate_id: str
    taken_by: EmailStr
    category: CrateCategory
    crate_weight: int
    sample_weight_twenty_larvae: float
    larvae_dm_percent: float | None = None
    larvae_moisture_percent: float | None = None
    frass_dm_percent: float | None = None
    frass_moisture_percent: float | None = None
    ph: float | None


class SampleUpdate(SQLModel):
    """An update object to be used as an update container with no required fields."""

    crate_date: datetime | None = None
    crate_id: str | None = None
    valid: bool | None = None
    taken_by: EmailStr | None = None
    category: CrateCategory | None = None
    crate_weight: int | None = None
    sample_weight_twenty_larvae: float | None = None
    larvae_dm_percent: float | None = None
    larvae_moisture_percent: float | None = None
    frass_dm_percent: float | None = None
    frass_moisture_percent: float | None = None
    ph: float | None = None


# Sample image models


class SampleImageBase(SQLModel):
    """A base model holding key information about sample images."""

    sample_id: UUID4
    url: str
    original_name: str
    valid: bool = True
    name: str
    larvae_count: int | None = None
    ai_larvae_count: int | None = None
    weight: float
    larvae_locations: dict | None = None
    inferred_crate_count: float | None = None
    ai_weight: float | None = None


class SampleImage(SampleImageBase, table=True):
    """A table definition overwriting default values for Sample images."""

    id: uuid.UUID = Field(default_factory=uuid.uuid4, primary_key=True)
    sample_id: uuid.UUID = Field(foreign_key="sample.id", nullable=False)
    sample: "Sample" = Relationship(back_populates="images")
    created_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
    location: str
    larvae_locations: dict | None = Field(sa_column=Column(JSON))
    ai_larvae_locations: dict | None = Field(sa_column=Column(JSON))


class SampleImagesCreateResponse(SQLModel):
    """A response container for returning the URLs of all images uploaded for a sample."""

    sample_id: uuid.UUID


class SampleImageRead(SampleImageBase):
    """A response container for returning a single SampleImage."""

    id: UUID4


class SampleImageUpdate(SQLModel):
    """Utility for processing SampleImage update requests."""

    valid: bool | None = None
    larvae_locations: list | None = None
    weight: float | None = None


class SampleImageReadSmall(SQLModel):
    """Utility for returning part of a SampleImage."""

    id: UUID4
    ai_larvae_count: int | None
    weight: float | None
    original_name: str
    valid: bool
    inferred_crate_count: int | None = None
    larvae_locations: list | None = None
    ai_weight: float | None = None


class SampleImagesRead(SQLModel):
    """A response container to return paginated images."""

    data: list[SampleImageRead]
    count: int
    page: int
    size: int
    has_next: bool


class SampleRead(SampleBase):
    """A DTO for reading a single Sample."""

    id: UUID4
    created_at: datetime
    updated_at: datetime

    @field_serializer("crate_date", "created_at", "updated_at")
    def serialize_created_at(self, date_field: datetime) -> str:
        """Serializes a date into a formatted string.

        :param date_field: The date to serialize.
        :return: A string with date in the format %Y-%m-%d
        """
        return date_field.strftime("%Y-%m-%d")

    images: list[SampleImageReadSmall]


class SampleReadMany(SQLModel):
    """A container to return many samples with pagination."""

    data: list[SampleRead]
    count: int
    page: int
    size: int
    has_next: bool
