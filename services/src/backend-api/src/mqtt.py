"""A module containing global database config and session."""

from collections.abc import Generator
from typing import Annotated

from fastapi import Depends
from mqtt_client.count_storage_processor import InferenceStorageProcessor
from mqtt_client.mqtt_processor import MqttProcessor
from mqtt_client.weight_storage_processor import WeightStorageProcessor
from settings import SETTINGS

MESSAGE_PROCESSORS = {"grower_counter": InferenceStorageProcessor(), "grower_weights": WeightStorageProcessor()}

MQTT_PROCESSOR = MqttProcessor(
    client_id="backend-api", configuration=SETTINGS.get_mqtt_config(), message_processors=MESSAGE_PROCESSORS
)


def get_mqtt_client() -> Generator[MqttProcessor, None, None]:
    """A session generator that opens a new session to the database via the global database engine.

    :return: Generator for a session
    """
    yield MQTT_PROCESSOR


MQTT_CLIENT = Annotated[MqttProcessor, Depends(get_mqtt_client)]
