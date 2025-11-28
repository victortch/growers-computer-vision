"""This module defines the routes for Sample and SampleImage CRUD."""

import logging
from datetime import UTC, datetime, timedelta
from typing import Annotated

from database import DB_SESSION
from fastapi import APIRouter, HTTPException, Query

from stats.models import MetricsReading
from stats.repository import (
    get_six_months_back_readings,
    get_weekly_data
)
from stats.utils import (
    get_six_months_back_first_day,
)

STATS_ROUTER = APIRouter()

LOGGER = logging.getLogger(__name__)


# CRUD Operations for Sample
@STATS_ROUTER.get("/")
def get_stats(session: DB_SESSION,
              category: Annotated[str, Query(..., description="Crate category filter")],
              date_str: Annotated[str, Query(..., description="Date in YYYY-MM-DD format")],
              ) -> list[MetricsReading]:
    """A route to fetch statistics regarding samples.

    :param session: The db session to use to fetch the data.
    :param category: Crate category to filter results.
    :param date_str: Chosen date to serve as filter.
    :return: List of seven MetricsReading objects containing the metrics needed for each day from 
    current date and six days back. (a week as time period) 
    """

    try:
        selected_date = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=UTC)
    except ValueError as err:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.") from err

    return get_weekly_data(
        start_date=selected_date - timedelta(days=6), end_date=selected_date, category=category, session=session
    )

@STATS_ROUTER.get("/six-months-readings", response_model=list[MetricsReading])
def get_six_months_readings_by_category(
    session: DB_SESSION,
    date_str: Annotated[str, Query(..., description="Date in YYYY-MM-DD format")],
    category: Annotated[str, Query(..., description="Crate category filter")],
) -> list[MetricsReading]:
    """Calculate the average sample weight for twenty larvae on a given date.

    Args:
        session (DB_SESSION): The database session used to execute queries.
        category (str): The category of the crates.
        date_str (str): Chosen date to server as a filter.

    Raises:
        HTTPException: 400 error if `date` is missing, not a valid string, or incorrectly formatted.

    Returns:
        List of six MetricsReading objects containing the metrics needed for each month from 
    current and six months back. (half an year as period) 
    """

    try:
        selected_date = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=UTC)
    except ValueError as err:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD.") from err

    return get_six_months_back_readings(
        start_date=get_six_months_back_first_day(selected_date), end_date=selected_date, category=category, session=session
    )
