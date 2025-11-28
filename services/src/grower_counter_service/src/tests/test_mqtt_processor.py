"""A unit test module containing unit tests for mqtt_processor module."""

import json
import unittest
from typing import ClassVar
from unittest.mock import Mock, patch

import paho.mqtt.client as mqtt
from message_processor import MessageProcessor
from mqtt_config import MqttConfiguration
from mqtt_processor import MqttProcessor


class TestMqttProcessor(unittest.TestCase):
    """A container class for MqttProcessor unit tests."""

    expected_client_id = "test_client_id"

    configuration_params: ClassVar[dict[str, str]] = {
        "hostname": "expected_hostname",
        "port": "expected_port",
        "input_topic": "expected_input_topic",
        "output_topic": "expected_output_topic",
        "alarm_topic": "expected_alarm_topic",
    }

    expected_config = MqttConfiguration(**configuration_params)  # type: ignore[arg-type]

    def setUp(self) -> None:
        """A setup for the tests in the class."""
        self.expected_message_processor = Mock(spec=MessageProcessor)

    @patch("mqtt_processor.MqttProcessor.generate_random_client_id")
    def test_initialization_doesnt_change_parameters(self, mock_random_client_id: Mock) -> None:
        """Tests that the instance created from the constructor of MqttProcessor does not change its parameters."""
        expected_uid = "random_uuid"
        mock_random_client_id.return_value = expected_uid

        test_mqtt_processor = MqttProcessor(
            self.expected_client_id, self.expected_config, self.expected_message_processor
        )

        assert test_mqtt_processor.configuration == self.expected_config
        assert test_mqtt_processor.message_processor == self.expected_message_processor
        assert test_mqtt_processor.callback_api_version == mqtt.CallbackAPIVersion.VERSION2
        assert test_mqtt_processor.configuration.port == self.configuration_params["port"]
        assert test_mqtt_processor.configuration.hostname == self.configuration_params["hostname"]
        assert test_mqtt_processor.configuration.input_topic == self.configuration_params["input_topic"]
        assert test_mqtt_processor.configuration.output_topic == self.configuration_params["output_topic"]
        assert test_mqtt_processor.configuration.alarm_topic == self.configuration_params["alarm_topic"]

        assert test_mqtt_processor._client_id.decode("utf-8") == expected_uid  # noqa: SLF001
        assert mock_random_client_id.call_count == 1

    @patch("mqtt_processor.uuid")
    def test_generate_random_client_id_formatting_correct(self, mock_uuid: Mock) -> None:
        """Tests whether the formatting of the random client id generation is correct."""
        expected_uid = "random_uuid"
        mock_uuid.uuid4.return_value = expected_uid

        result_id = MqttProcessor.generate_random_client_id(self.expected_client_id)

        assert result_id == f"{self.expected_client_id}_{expected_uid}"

    @patch("mqtt_processor.MqttProcessor.publish")
    @patch("mqtt_processor.json")
    def test_on_message_invokes_processing(self, mock_json: Mock, mock_publish: Mock) -> None:
        """Tests that the on_message callback in the processor correctly invokes the process function of the MessageProcessor instance."""
        mock_publish.return_value = None

        expected_load_return_value = "test"
        mock_json.loads.return_value = expected_load_return_value

        test_mqtt_processor = MqttProcessor(
            self.expected_client_id, self.expected_config, self.expected_message_processor
        )

        expected_message = mqtt.MQTTMessage()
        expected_message.payload = json.dumps({"test": "test"}).encode("utf-8")

        processed_return_value = "processed"
        self.expected_message_processor.process_message.return_value = processed_return_value

        test_mqtt_processor.on_message(Mock(), {}, expected_message)

        assert mock_json.loads.call_count == 1
        assert mock_json.loads.call_args_list[0].args[0] == expected_message.payload

        assert self.expected_message_processor.process_message.call_count == 1
        assert self.expected_message_processor.process_message.call_args_list[0].args[0] == expected_load_return_value
        assert mock_publish.call_count == 1

        mock_publish_args = mock_publish.call_args_list[0].args
        mock_publish_kwargs = mock_publish.call_args_list[0].kwargs

        assert mock_publish_args[0] == self.expected_config.output_topic
        assert mock_publish_args[1] == processed_return_value
        assert mock_publish_kwargs["qos"] == 0

    @patch("mqtt_processor.MqttProcessor.publish")
    @patch("mqtt_processor.MqttProcessor.publish_alarm")
    @patch("mqtt_processor.json")
    def test_on_message_json_parse_failure_alarm_sent(
        self, mock_json: Mock, mock_publish_alarm: Mock, mock_publish: Mock
    ) -> None:
        """Tests whether the on_message callback sends an error once an error in converting the message to json occurs."""
        error = TypeError()
        mock_json.loads.side_effect = [error]
        mock_json.loads.return_value = None
        mock_publish_alarm.return_value = None

        test_mqtt_processor = MqttProcessor(
            self.expected_client_id, self.expected_config, self.expected_message_processor
        )

        expected_message = mqtt.MQTTMessage()
        expected_message.payload = json.dumps({"test": "test"}).encode("utf-8")

        test_mqtt_processor.on_message(Mock(), {}, expected_message)

        assert mock_publish_alarm.call_count == 1
        assert mock_publish.call_count == 0

        assert mock_publish_alarm.call_args_list[0].args[0] == error
        assert mock_publish_alarm.call_args_list[0].args[1] == expected_message

        assert self.expected_message_processor.process_message.call_count == 0

    @patch("mqtt_processor.MqttProcessor.publish")
    @patch("mqtt_processor.MqttProcessor.publish_alarm")
    @patch("mqtt_processor.json")
    def test_on_message_process_failure_alarm_sent(
        self, mock_json: Mock, mock_publish_alarm: Mock, mock_publish: Mock
    ) -> None:
        """Tests whether the on_message callback sends an error once an error in processing the message occurs."""
        error = ValueError()
        mock_json.loads.return_value = None
        mock_publish_alarm.return_value = None
        self.expected_message_processor.process_message.side_effect = [error]

        test_mqtt_processor = MqttProcessor(
            self.expected_client_id, self.expected_config, self.expected_message_processor
        )

        expected_message = mqtt.MQTTMessage()
        expected_message.payload = json.dumps({"test": "test"}).encode("utf-8")

        test_mqtt_processor.on_message(Mock(), {}, expected_message)

        assert mock_publish_alarm.call_count == 1
        assert mock_publish.call_count == 0

        assert mock_publish_alarm.call_args_list[0].args[0] == error
        assert mock_publish_alarm.call_args_list[0].args[1] == expected_message

        assert mock_json.loads.call_count == 1
        assert self.expected_message_processor.process_message.call_count == 1
        assert mock_publish.call_count == 0

    @patch("mqtt_processor.MqttProcessor.publish")
    @patch("mqtt_processor.time")
    def test_publish_alarm(self, mock_time: Mock, mock_publish: Mock) -> None:
        """Tests the publish_alarm method send data to correct topic."""
        mock_publish.return_value = None

        expected_service_name = "grower_counter_service"
        expected_time = "test"
        mock_time.time.return_value = expected_time
        error = TypeError()
        expected_message = mqtt.MQTTMessage()
        expected_message.payload = json.dumps({"test": "test"}).encode("utf-8")

        expected_alarm = {
            "error_type": str(type(error)),
            "error_message": str(error),
            "on_message": str(expected_message.payload),
            "timestamp": expected_time,
            "service": expected_service_name,
        }

        test_mqtt_processor = MqttProcessor(
            self.expected_client_id, self.expected_config, self.expected_message_processor
        )

        actual_alarm = test_mqtt_processor.publish_alarm(error, expected_message)

        assert actual_alarm == expected_alarm
        assert mock_publish.call_count == 1

        assert mock_publish.call_args_list[0].args[0] == self.expected_config.alarm_topic
        assert mock_publish.call_args_list[0].args[1] == json.dumps(actual_alarm)

    @patch("mqtt_processor.MqttProcessor.loop_forever")
    @patch("mqtt_processor.MqttProcessor.subscribe")
    @patch("mqtt_processor.MqttProcessor.connect")
    def test_run_orchestrates_with_correct_params(
        self, mock_connect: Mock, mock_subscribe: Mock, mock_loop_forever: Mock
    ) -> None:
        """Tests whether the run method orchestrates the invocations properly."""
        mock_connect.return_value = None
        mock_subscribe.return_value = None
        mock_loop_forever.return_value = None
        expected_keepalive = 60
        expected_subscribe_qos = 0

        test_mqtt_processor = MqttProcessor(
            self.expected_client_id, self.expected_config, self.expected_message_processor
        )

        test_mqtt_processor.run()

        assert mock_connect.call_count == 1
        assert mock_subscribe.call_count == 1
        assert mock_loop_forever.call_count == 1

        actual_connect_args = mock_connect.call_args_list[0].args

        assert actual_connect_args[0] == self.expected_config.hostname
        assert actual_connect_args[1] == self.expected_config.port
        assert actual_connect_args[2] == expected_keepalive

        actual_subscribe_args = mock_subscribe.call_args_list[0].args

        assert actual_subscribe_args[0] == self.expected_config.input_topic
        assert actual_subscribe_args[1] == expected_subscribe_qos

        assert mock_loop_forever.call_args_list[0].kwargs["retry_first_connection"] is True
