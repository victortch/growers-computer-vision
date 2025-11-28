"""Module containing main module unit tests."""

import unittest
from unittest.mock import Mock, patch

import main
from main import get_runtime_args, get_variables_from_env


class TestMain(unittest.TestCase):
    """Class container for main unit tests."""

    @patch("main.argparse.ArgumentParser")
    def test_get_runtime_args(self, mock_argument_parser: Mock) -> None:
        """Tests whether the results of argument parser parse are modified before returned."""
        expected_args_returned = {"test": "test"}
        parser = Mock()

        mock_argument_parser.return_value = parser

        mock_argument_parser.add_argument.return_value = None

        parser.parse_args.return_value = expected_args_returned

        result = get_runtime_args()

        assert result == expected_args_returned
        assert parser.add_argument.call_args_list[0].args[0] == "--username"
        assert parser.add_argument.call_args_list[1].args[0] == "--password"

    @patch("main.MqttConfiguration")
    @patch("main.os")
    @patch("main.load_dotenv")
    def test_get_variables_from_env(self, mock_load_dotenv: Mock, mock_os: Mock, mock_mqtt_config: Mock) -> None:
        """Checks whether variables are correctly extracted and returned from environment."""
        expected_env_path = Mock()

        mqtt_config_object = Mock
        mock_mqtt_config.return_value = mqtt_config_object
        mock_load_dotenv.return_value = "None"
        expected_os_getenv_params = [
            "MQTT_HOSTNAME",
            "MQTT_PORT",
            "MQTT_INPUT_TOPIC",
            "MQTT_OUTPUT_TOPIC",
            "MQTT_ALARM_TOPIC",
        ]

        expected_os_getenv_results = ["MQTT_HOSTNAME", "1", "MQTT_INPUT_TOPIC", "MQTT_OUTPUT_TOPIC", "MQTT_ALARM_TOPIC"]

        mock_os.getenv.side_effect = expected_os_getenv_results

        result = get_variables_from_env(expected_env_path)

        mock_load_dotenv_kwargs = mock_load_dotenv.call_args_list[0].kwargs
        assert mock_load_dotenv_kwargs["override"] is False
        assert mock_load_dotenv_kwargs["verbose"] is True
        assert mock_load_dotenv_kwargs["dotenv_path"] == expected_env_path

        assert result == mqtt_config_object

        for idx in range(len(expected_os_getenv_results)):
            assert mock_os.getenv.call_args_list[idx].args[0] == expected_os_getenv_params[idx]

    @patch("main.MqttProcessor")
    @patch("main.YoloInferenceProcessor")
    @patch("main.get_runtime_args")
    @patch("main.get_variables_from_env")
    def test_main(
        self,
        mock_get_vars_from_env: Mock,
        mock_get_runtime_args: Mock,
        mock_yolo_processor: Mock,
        mock_mqtt_processor: Mock,
    ) -> None:
        """Test entrypoint orchestration."""
        mock_env_vars = Mock()
        mock_get_vars_from_env.return_value = mock_env_vars
        mock_runtime_args = Mock()
        expected_username = "username"
        expected_pass = "qq"  # noqa: S105
        mock_runtime_args.username = expected_username
        mock_runtime_args.password = expected_pass
        expected_yolo_processor = Mock()
        mock_yolo_processor.return_value = expected_yolo_processor
        expected_mqtt_processor = Mock()
        mock_mqtt_processor.return_value = expected_mqtt_processor

        mock_get_runtime_args.return_value = mock_runtime_args

        main.main()

        assert mock_get_vars_from_env.call_count == 1
        assert mock_get_vars_from_env.call_args_list[0].args[0] == main.ENV_CONFIG_PATH

        assert mock_get_runtime_args.call_count == 1

        assert mock_yolo_processor.call_count == 1
        assert mock_yolo_processor.call_args_list[0].args[0] == main.MODEL_PATH

        actual_mqtt_processor_kwargs = mock_mqtt_processor.call_args_list[0].kwargs

        assert actual_mqtt_processor_kwargs["client_id"] == "grower_counter_service"
        assert actual_mqtt_processor_kwargs["configuration"] == mock_env_vars
        assert actual_mqtt_processor_kwargs["configuration"].username == expected_username
        assert actual_mqtt_processor_kwargs["configuration"].password == expected_pass
        assert actual_mqtt_processor_kwargs["message_processor"] == expected_yolo_processor
