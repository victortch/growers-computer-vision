import argparse
import logging
import os
from pathlib import Path

from dotenv import load_dotenv
from image_event_handler import ImageEventHandler
from mqtt_config import MqttConfiguration
from mqtt_producer import MqttProducer
from watchdog.observers.polling import PollingObserverVFS

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)

PATH_TO_WATCH = Path(os.getenv("PATH_TO_WATCH", "./files"))
DESTINATION_LOCATION = Path(os.getenv("DESTINATION_LOCATION", "./destination"))
ENV_CONFIG_PATH = Path(".env")
IMAGE_FILE_ACCEPTED_PATTERNS = ["*.jpg", "*.png", "*.jpeg"]


def get_variables_from_env(env_path: Path) -> MqttConfiguration:
    """A utility function which fetches env vars and store them in a dataclass for ease of use.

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
        "output_topic": os.getenv("MQTT_OUTPUT_TOPIC"),
        "alarm_topic": os.getenv("MQTT_ALARM_TOPIC"),
    }

    LOGGER.info(f"config: {result!s}")

    # Type ignoring the unpack since it doesn't make sense to pas all variables
    return MqttConfiguration(**result)  # type: ignore[arg-type]


def get_runtime_args() -> argparse.Namespace:
    """Returns the runtime arguments passed to the function.

    :return: The namespace of args for the invocation
    """
    parser = argparse.ArgumentParser(description="Configuration parameters")
    parser.add_argument("--username", type=str, help="The username for mqtt connection", default=None)
    parser.add_argument("--password", type=str, help="The password for mqtt connection", default=None)

    return parser.parse_args()


def main() -> None:
    mqtt_config = get_variables_from_env(ENV_CONFIG_PATH)

    runtime_args = get_runtime_args()

    if not mqtt_config:
        LOGGER.error("Configuration file for mqtt connection missing or cannot be parsed")
        return

    mqtt_config.username = runtime_args.username
    mqtt_config.password = runtime_args.password

    client_id = "file-watcher"

    LOGGER.info(f"Starting MqttProcessor with id {client_id}")

    mqtt_producer = MqttProducer(client_id, mqtt_config)

    event_handler = ImageEventHandler(mqtt_producer=mqtt_producer,
                                      destination=DESTINATION_LOCATION,
                                      patterns=IMAGE_FILE_ACCEPTED_PATTERNS)

    LOGGER.info("Creating observer...")
    observer = PollingObserverVFS(stat=os.stat, listdir=os.scandir, polling_interval=3)

    LOGGER.info(f"Starting observer with path to watch: {PATH_TO_WATCH}, recursive : true")

    try:
        observer.schedule(event_handler, str(PATH_TO_WATCH), recursive=True)
        observer.start()
        mqtt_producer.run()
    finally:
        LOGGER.info("Terminating observer..")
        mqtt_producer.loop_stop()
        observer.stop()
        observer.join()


if __name__ == "__main__":
    main()
