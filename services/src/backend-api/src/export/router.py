"""Route for exports of data in the front-end."""

import csv
import logging
from datetime import UTC, datetime
from io import StringIO

from database import DB_SESSION
from fastapi import APIRouter
from sample.models import Sample, SampleImage
from sqlmodel import extract, select
from starlette.responses import StreamingResponse

EXPORT_ROUTER = APIRouter()

LOGGER = logging.getLogger(__name__)


@EXPORT_ROUTER.get("/sample")
def export_sample_data_csv(session: DB_SESSION) -> StreamingResponse:
    """Exports all sample data and puts it in a CSV.

    :param session: The db session to use
    :return: Returns a streaming response with the file data.
    """
    now = datetime.now(tz=UTC).date()
    current_month = now.month
    current_year = now.year

    LOGGER.info(f"Exporting data to CSV for month: {current_year}-{current_month}")

    # Fetch records where created_at matches the current month and year
    statement = (
        select(Sample, SampleImage)
        .where(extract("month", Sample.created_at) == current_month)
        .where(extract("year", Sample.created_at) == current_year)
    ).join(SampleImage)

    samples = session.exec(statement).all()

    csv_file = StringIO()
    writer = csv.writer(csv_file)

    sample_column_names = list(Sample.__fields__.keys())  # type: ignore[attr-defined]
    sample_image_column_names = list(SampleImage.__fields__.keys())  # type: ignore[attr-defined]
    column_names = []
    column_names.extend(sample_column_names)
    column_names.extend(sample_image_column_names)

    writer.writerow(column_names)

    for sample_row in samples:
        sample = sample_row[0]
        sample_image = sample_row[1]
        result = [getattr(sample, col) for col in sample_column_names]
        result.extend([getattr(sample_image, col) for col in sample_image_column_names])

        writer.writerow(result)

    csv_file.seek(0)
    filename = f"samples-{current_month}-{current_year}.csv"

    return StreamingResponse(
        csv_file,
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={filename}", "Content-Type": "text/csv"},
    )
