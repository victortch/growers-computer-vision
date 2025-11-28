from datetime import datetime, UTC, timedelta
from unittest import TestCase

from stats.utils import get_percent_change, get_current_month_first_day, get_previous_month_first_day


class TestStatUtils(TestCase):

    def test_get_percent_change_returns_correct_change(self):
        test_current_value = 100
        test_initial_value = 50

        result = get_percent_change(test_current_value, test_initial_value)

        expected_result = round(((test_current_value - test_initial_value) / test_initial_value) * 100, 2)

        assert result == expected_result

        # Assert the actual value since it is easy to calculate and ensures the test has not changed in bad manner
        assert result == 100

    def test_get_percent_change_no_current_value(self):
        test_current_value = 0
        test_initial_value = 50

        result = get_percent_change(test_current_value, test_initial_value)

        expected_result = round(((test_current_value - test_initial_value) / test_initial_value) * 100, 2)

        assert result == expected_result

        # Assert the actual value since it is easy to calculate and ensures the test has not changed in bad manner
        assert result == -100

    def test_get_percent_change_no_initial_value_returns_100_percent(self):
        test_current_value = 100
        test_initial_value = 0

        result = get_percent_change(test_current_value, test_initial_value)

        # Assert the actual value since it is easy to calculate and ensures the test has not changed in bad manner
        assert result == 100

    def test_get_current_month_first_day_returns_appropriate_date(self):
        """Returns the first day of current month.

        :return: Datetime for first day of current month
        """
        runtime = datetime.now(tz=UTC)
        runtime_first_day_of_month = runtime.replace(day=1).date()

        result = get_current_month_first_day().date()

        assert result == runtime_first_day_of_month

    def test_get_previous_month_first_day_returns_appropriate_date(self):
        runtime = datetime.now(tz=UTC)
        runtime_first_day_of_month = runtime.replace(day=1).date()

        last_month_first_day = (runtime_first_day_of_month - timedelta(days=1)).replace(day=1)

        result = get_previous_month_first_day().date()

        assert result == last_month_first_day
