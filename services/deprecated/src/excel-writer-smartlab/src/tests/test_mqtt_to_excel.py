"""A unit test module containing unit tests for mqtt_processor module."""

import json
import unittest
from unittest.mock import MagicMock, patch

import pandas as pd
from mqtt_config import MqttConfiguration

from mqtt_to_excel import MqttProcessor


class TestMqttProcessor(unittest.TestCase):
    """A container class for MqttProcessor unit tests."""

    @patch("paho.mqtt.client.Client.connect")
    def setUp(self, mock_connect: MagicMock) -> None:
        """A setup for the tests in the class."""
        self.mqtt_config = MqttConfiguration(input_topic="excel", output_topic="save")
        self.mqtt_client = MqttProcessor(client_id="test_client", configuration=self.mqtt_config)

    @patch("paho.mqtt.client.Client.publish")
    def test_on_message_valid_json(self, mock_publish: MagicMock) -> None:
        """Tests with valid json from mqtt."""
        mock_message = MagicMock()
        mock_message.payload = json.dumps(
            {"location": "test_location", "larvae_count": 100, "larvae_area": 50.0}
        ).encode("utf-8")

        # Mock Excel file writing using pandas
        with (
            patch("pandas.DataFrame.to_excel") as mock_to_excel,
            patch("pandas.read_excel", return_value=pd.DataFrame()),
            patch("pathlib.Path.exists", return_value=True),
        ):
            self.mqtt_client.on_message(client=None, userdata=None, msg=mock_message)

            # Check if to_excel was called to save data
            assert mock_to_excel.called is True

            # Check if the message was published after processing
            mock_publish.assert_called_once_with(self.mqtt_config.output_topic, qos=0)

    @patch("paho.mqtt.client.Client.publish")
    def test_on_message_invalid_json(self, mock_publish: MagicMock) -> None:
        """Tests with invalid json from mqtt."""
        mock_message = MagicMock()
        mock_message.payload = b"invalid json payload"

        self.mqtt_client.on_message(client=None, userdata=None, msg=mock_message)

        assert mock_publish.called is True

    @patch("pandas.read_excel")
    @patch("pandas.DataFrame.to_excel")
    @patch("pathlib.Path.exists", return_value=False)
    def test_save_message_to_excel_creates_new_file(
        self, mock_exists: MagicMock, mock_to_excel: MagicMock, mock_read_excel: MagicMock
    ) -> None:
        """Tests that the saves message to an excel file."""
        message = {"location": "new_location", "larvae_count": 10, "larvae_area": 5.0}

        # Call the method
        self.mqtt_client.save_message_to_excel(message)

        # Check that the Excel writing function was called
        mock_to_excel.assert_called_once()

    @patch("pandas.read_excel")
    @patch("pandas.DataFrame.to_excel")
    @patch("pathlib.Path.exists", return_value=True)
    def test_save_message_to_excel_appends_to_existing_file(
        self, mock_exists: MagicMock, mock_to_excel: MagicMock, mock_read_excel: MagicMock
    ) -> None:
        """Tests that uses pandas method to add a row to an excel file."""
        existing_data = pd.DataFrame(
            {"timestamp": ["2024-01-01"], "location": ["existing_location"], "larvae_count": [10], "larvae_area": [4.0]}
        )
        mock_read_excel.return_value = existing_data

        # Sample message
        message = {"location": "new_location", "larvae_count": 10, "larvae_area": 5.0}

        # Call the method
        self.mqtt_client.save_message_to_excel(message)

        # Check if read_excel was called
        mock_read_excel.assert_called_once()

        # Check that the Excel writing function was called
        mock_to_excel.assert_called_once()

    @patch("paho.mqtt.client.Client.subscribe")
    def test_on_subscribe(self, mock_subscribe: MagicMock) -> None:
        """Test that execute the mqtt client with subscribe."""
        self.mqtt_client.on_subscribe(client=None, userdata=None, mid=1, reason_code_list=[0], properties=None)
        mock_subscribe.assert_not_called()  # As the method logs subscription, no additional behavior

    @patch("paho.mqtt.client.Client.publish")
    def test_on_publish(self, mock_publish: MagicMock) -> None:
        """Test that execute the mqtt client with publish."""
        self.mqtt_client.on_publish(client=None, userdata=None, mid=1, reason_code=0, properties=None)
        mock_publish.assert_not_called()  # As the method just logs the publishing, no additional behavior


if __name__ == "__main__":
    unittest.main()
