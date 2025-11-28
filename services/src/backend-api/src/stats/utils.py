"""A utility module for stats computation."""

from datetime import UTC, datetime, timedelta
from dateutil.relativedelta import relativedelta

def get_percent_change(current_value: float | None, initial_value: float | None) -> float:
    """Gets the percent change between two numbers.

    :param current_value: The current value
    :param initial_value: The last value
    :return:
    """
    if not current_value:
        current_value = 0

    if not initial_value:
        initial_value = 0

    if initial_value == 0:
        return 100

    return round(((current_value - initial_value) / initial_value) * 100, 2)


def get_current_month_first_day() -> datetime:
    """Returns the first day of current month.

    :return: Datetime for first day of current month
    """
    today = datetime.now(tz=UTC)
    return today.replace(day=1)


def get_previous_month_first_day() -> datetime:
    """Returns the first day of previous month.

    :return: Returns a datetime object representing the first day of the previous month
    """
    current_month_first_day = get_current_month_first_day()
    return (current_month_first_day - timedelta(days=1)).replace(day=1)

def get_six_months_back_first_day(specified_date: datetime) -> datetime:
    """Returns the first day of the month, 6 months before the current month.

    :return: Datetime for the first day of the month 6 months ago
    """
    six_months_back = specified_date - relativedelta(months=5)
    return six_months_back.replace(day=1)

