"""A models container for the dashboard route."""

from datetime import date

from sqlmodel import SQLModel


class Reading(SQLModel):
    """A reading class acting as a container for data."""

    reading_date: date | None = None
    value: int | float | None = 0

class MetricsReading(SQLModel):
    """A reading class acting as a container for metrics."""

    reading_date: date | None = None
    total_value: int | None = 0
    avg_frass_value: float | None = 0
    avg_ph: float | None = 0
    avg_weight_per_larvae: float | None = 0
