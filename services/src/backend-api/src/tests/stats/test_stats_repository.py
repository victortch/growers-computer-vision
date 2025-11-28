from datetime import datetime, timedelta, UTC
from unittest import TestCase
from unittest.mock import Mock, patch

from stats.repository import get_average_larva_weight_by_date, get_monthly_larvae_readings, get_totals_for_period, get_today_total


class TestStatsRepository(TestCase):

    @patch("stats.repository.DB_SESSION")
    def test_get_monthly_larvae_readings_has_values(self, mock_session):
        expected_execution = Mock()
        expected_result = Mock()
        expected_result.total = 10
        expected_result.daily_average = 12.5
        expected_execution.one.return_value = expected_result
        mock_session.execute.return_value = expected_execution
        expected_datetime = datetime.now()
        expected_date = expected_datetime.date()

        result = get_monthly_larvae_readings(expected_datetime, mock_session)

        assert len(result) == 2
        actual_sum_reading = result[0]
        actual_average_reading = result[1]

        assert actual_sum_reading.reading_date == expected_date
        assert actual_sum_reading.value == expected_result.total

        assert actual_average_reading.reading_date == expected_date
        assert actual_average_reading.value == round(expected_result.daily_average, 2)

    @patch("stats.repository.DB_SESSION")
    def test_get_monthly_larvae_readings_has_no_values(self, mock_session):
        expected_execution = Mock()
        expected_result = Mock()
        expected_result.total = None
        expected_result.daily_average = None
        expected_execution.one.return_value = expected_result
        mock_session.execute.return_value = expected_execution
        expected_datetime = datetime.now()
        expected_date = expected_datetime.date()

        result = get_monthly_larvae_readings(expected_datetime, mock_session)

        assert len(result) == 2
        actual_sum_reading = result[0]
        actual_average_reading = result[1]

        assert actual_sum_reading.reading_date == expected_date
        assert actual_sum_reading.value == 0

        assert actual_average_reading.reading_date == expected_date
        assert actual_average_reading.value == 0

    @patch("stats.repository.DB_SESSION")
    def test_get_today_total(self, mock_session):
        expected_today = datetime.now(tz=UTC).date()
        mock_session_execute = Mock()
        mock_session_execute.scalar.return_value = 20
        mock_session.execute.return_value = mock_session_execute

        result = get_today_total(mock_session)

        assert result.reading_date == expected_today
        assert result.value == 20

    @patch("stats.repository.DB_SESSION")
    def test_get_average_larva_weight_by_date_has_values(self, mock_session):
        expected_date = datetime.now().date()
        expected_execution = Mock()
        expected_execution.first.return_value = 5.5
        mock_session.exec.return_value = expected_execution
    
        result = get_average_larva_weight_by_date(mock_session, expected_date)
    
        assert result.reading_date == expected_date
        assert result.value == 5.5
    
    @patch("stats.repository.DB_SESSION")
    def test_get_average_larva_weight_by_date_has_no_values(self, mock_session):
        expected_date = datetime.now().date()
        expected_execution = Mock()
        expected_execution.first.return_value = None
        mock_session.exec.return_value = expected_execution
    
        result = get_average_larva_weight_by_date(mock_session, expected_date)
    
        assert result.reading_date == expected_date
        assert result.value == 0.0