"""Entrypoint for a ML service with custom MqttProcessor."""

import argparse
import logging
import os
from pathlib import Path

from dotenv import load_dotenv

from message_processor import ExcelWriterProcessor, MessageProcessor
from mqtt_config import MqttConfiguration
from mqtt_processor import MqttProcessor

LOGGER = logging.getLogger()
ENV_CONFIG_PATH = Path(".env")
DESTINATION_LOCATION = Path(os.getenv("DESTINATION_LOCATION", "./"))
OUTPUT_FILE_NAME = "larvae_data.xlsx"
OUTPUT_FILE_PATH = DESTINATION_LOCATION / OUTPUT_FILE_NAME


def get_runtime_args() -> argparse.Namespace:
    """Returns the runtime arguments passed to the function.

    :return: The namespace of args for the invocation
    """
    parser = argparse.ArgumentParser(description="Configuration parameters")
    parser.add_argument("--username", type=str, help="The username for mqtt connection", default=None)
    parser.add_argument("--password", type=str, help="The password for mqtt connection", default=None)

    return parser.parse_args()


def get_variables_from_env(env_path: Path) -> MqttConfiguration:
    """A utility function which fetches env vars and stores them in a dataclass for ease of use.

    If the env var is not present it will be loaded from the local .env file
    :param env_path: The path to the default .env file
    :return: MqttConfiguration instance
    """
    loading_result = load_dotenv(override=False, verbose=True, dotenv_path=env_path)

    if loading_result:
        LOGGER.info(f"Environment loaded from .env file: {env_path}")

    result = {
        "hostname": os.getenv("MQTT_HOSTNAME"),
        "port": int(os.getenv("MQTT_PORT", "-1")),
        "input_topic": os.getenv("MQTT_INPUT_TOPIC"),
        "output_topic": os.getenv("MQTT_OUTPUT_TOPIC"),
        "alarm_topic": os.getenv("MQTT_ALARM_TOPIC"),
    }

    LOGGER.info(f"config: {result!s}")

    # Type ignoring the unpack since it doesn't make sense to pas all variables
    return MqttConfiguration(**result)  # type: ignore[arg-type]


def main() -> None:
    """The entrypoint of the service.

    :return:
    """
    mqtt_config = get_variables_from_env(ENV_CONFIG_PATH)

    runtime_args = get_runtime_args()

    if not mqtt_config:
        LOGGER.error("Configuration file for mqtt connection missing or cannot be parsed")
        return

    mqtt_config.username = runtime_args.username
    mqtt_config.password = runtime_args.password

    client_id = "excel-writer-smartlab"

    LOGGER.info(f"Starting MqttProcessor with id {client_id}")

    message_processor: MessageProcessor = ExcelWriterProcessor(destination_path=OUTPUT_FILE_PATH)

    client = MqttProcessor(client_id=client_id, configuration=mqtt_config, message_processor=message_processor)

    client.run()


if __name__ == "__main__":
    main()
