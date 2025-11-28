"""This module contains database interaction fetching data for statistics."""

# ruff: noqa: E712 Ignoring since we cant perform if checks in SQLAlchemy operators
from datetime import UTC, date, datetime, timedelta

from database import DB_SESSION
from sample.models import Sample
from sqlalchemy import Date, Select, func
from sqlmodel import cast, desc, extract, select
from dateutil.relativedelta import relativedelta

from stats.models import Reading, MetricsReading


def get_monthly_larvae_readings(when: datetime, session: DB_SESSION) -> tuple[Reading, Reading]:
    """Fetches a total larvae count for a particular month.

    :param when: The date for which to fetch the data
    :param session: The db session to use.
    :return: Returns a tuple containing total and average larvae counts.
    """
    stmt: Select = select(
        func.sum(Sample.avg_ai_larvae_count).label("total"),
        (func.sum(Sample.avg_ai_larvae_count) / func.count(Sample.created_at)).label("daily_average"),
        # type: ignore[arg-type]
    ).where(
        (Sample.valid == True)  # type: ignore[operator]
        & (extract("year", Sample.created_at) == when.year)
        & (extract("month", Sample.created_at) == when.month)
    )

    result = session.execute(stmt).one()

    sum_reading = Reading(reading_date=when.date(), value=result.total if result.total is not None else 0)

    average_reading = Reading(
        reading_date=when.date(), value=round(result.daily_average, 2) if result.daily_average is not None else 0
    )

    return sum_reading, average_reading

def get_today_total(session: DB_SESSION) -> Reading:
    """Returns the sum of Sample.avg_ai_larvae_count for the current day in a Reading.

    @param session: The db session to utilize for the call
    @return: Reading with today date and the result value
    """
    today = datetime.now(tz=UTC).date()
    stmt: Select = select(func.sum(Sample.avg_ai_larvae_count)).where(
        (Sample.valid == True) & (cast(Sample.created_at, Date) == cast(today, Date))  # type: ignore[operator]
    )
    result = session.execute(stmt).scalar() or 0

    return Reading(reading_date=today, value=result)

def get_weekly_data(start_date: datetime, end_date: datetime, category: str, session: DB_SESSION) -> list[MetricsReading]:
    """Fetches the total count of larvae for a period denoted by start date and end date.

    :param start_date: The start date for the range period.
    :param end_date: The end date for the range period.
    :param category: Crate category to filter results.
    :param session: The db session to use.
    :return: A list of reading containing a date and a value for the weekly totals.
    """
    start_date_zero_hour = start_date.date()
    end_date_zero_hour = end_date.date() + timedelta(days=1)
    stmt: Select = (
        select(
            func.date_trunc("day", Sample.created_at).label("day"),
            func.sum(Sample.avg_ai_larvae_count).label("total_value"),
            func.avg(Sample.frass_moisture_percent).label("avg_frass_value"),
            func.avg(Sample.ph).label("avg_ph"),
            func.avg(Sample.sample_weight_twenty_larvae).label("avg_weight_per_larvae")
        )
        .where(
            (Sample.valid == True)
            & (Sample.created_at >= start_date_zero_hour)
            & (Sample.created_at < end_date_zero_hour),
            Sample.category == category
        )
        .group_by(func.date_trunc("day", Sample.created_at))
        .order_by(desc(func.date_trunc("day", Sample.created_at)))
    )
    results = session.execute(stmt).all()

    # Prepare a dictionary with default zero values for all months
    weekly_data: dict[date, MetricsReading] = {}
    current = start_date_zero_hour
    while current < end_date_zero_hour:
        weekly_data[current] = MetricsReading(
            reading_date=current,
            total_value=0,
            avg_frass_value=0.0,
            avg_ph=0.0,
            avg_weight_per_larvae=0.0,
        )
        current += timedelta(days=1)

    # Fill in actual results
    for row in results:
        weekly_data[row.day.date()] = MetricsReading(
            reading_date=row.day.date(),
            total_value=row.total_value or 0,
            avg_frass_value=row.avg_frass_value or 0.0,
            avg_ph=row.avg_ph or 0.0,
            avg_weight_per_larvae=round((row.avg_weight_per_larvae or 0.0) / 20 * 1000, 4)
        )

    return list(weekly_data.values())

def get_six_months_back_readings(
    start_date: datetime, end_date: datetime, category: str, session: DB_SESSION
) -> list[MetricsReading]:
    """Fetches the total count of larvae for a period denoted by start date and end date.

    :param start_date: The start date for the range period.
    :param end_date: The end date for the range period.
    :param session: The db session to use.
    :param category: Crate category to filter results.
    :return: A list of reading containing a date and a value for the weekly totals.
    """
    start_month = start_date.replace(day=1).date()
    end_month = end_date.replace(day=1).date()
    stmt: Select = (
        select(
            func.date_trunc("month", Sample.created_at).label("month"),
            func.sum(Sample.avg_ai_larvae_count).label("total_value"),
            func.avg(Sample.frass_moisture_percent).label("avg_frass_value"),
            func.avg(Sample.ph).label("avg_ph"),
            func.avg(Sample.sample_weight_twenty_larvae).label("avg_weight_per_larvae")
        )
        .where(
            (Sample.valid == True)
            & (Sample.created_at >= start_month)
            & (Sample.created_at < end_month + relativedelta(months=1)),
            Sample.category == category,
        )
        .group_by(func.date_trunc("month", Sample.created_at))
        .order_by(func.date_trunc("month", Sample.created_at))
    )
    results = session.execute(stmt).all()

    monthly_data: dict[date, MetricsReading] = {}
    current = start_month
    while current <= end_month:
        monthly_data[current] = MetricsReading(
            reading_date=current,
            total_value=0,
            avg_frass_value=0.0,
            avg_ph=0.0,
            avg_weight_per_larvae=0.0,
        )
        current = (current + relativedelta(months=1)).replace(day=1)

    for row in results:
        monthly_data[row.month.date()] = MetricsReading(
            reading_date=row.month.date(),
            total_value=row.total_value or 0,
            avg_frass_value=row.avg_frass_value or 0.0,
            avg_ph=row.avg_ph or 0.0,
            avg_weight_per_larvae=round((row.avg_weight_per_larvae or 0.0) / 20 * 1000, 4)
        )

    return list(monthly_data.values())
