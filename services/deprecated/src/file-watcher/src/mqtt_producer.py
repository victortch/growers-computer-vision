import json
import logging
import time
import uuid
from typing import Any, no_type_check

import paho.mqtt.client as mqtt
from mqtt_config import MqttConfiguration

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger()


class MqttProducer(mqtt.Client):
    def __init__(self, client_id: str, configuration: MqttConfiguration) -> None:
        """A parameter constructor of the MqttProducer class.

        :param client_id: The client id to assign to the Client
        :param configuration: An instance of type MqttConfiguration that contains client config
        """
        unique_client_id = self.generate_random_client_id(client_id)
        super().__init__(client_id=unique_client_id, callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        self.configuration = configuration

        LOGGER.info(f"Creating a MqttProducer with config: {self.configuration}")

    @staticmethod
    def generate_random_client_id(client_id: str) -> str:
        """Generates a random client_id from the user passed client_id by appending uuid after it.

        :param client_id: The initial client id
        :return: A string in the format {client_id}_{uuid}
        """
        return f"{client_id}_{uuid.uuid4()}"

    @no_type_check
    # Ignoring type check since intentionally violating Liskov substitution
    def on_connect(
        self,
        client: mqtt.Client,
        userdata: dict[str, Any],
        connect_flags: mqtt.ConnectFlags,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        """The function that is invoked once the client is connected to a broker.

        :param client: The actual client used
        :param userdata: any user data details
        :param connect_flags: provides information about any additional flags utilized
        :param reason_code: the status code of the connection call
        :param properties: any additional properties passed
        :return:
        """
        _, _, _ = client, userdata, properties

        LOGGER.info(f"Attempting connection: {connect_flags!s}")

        if reason_code != 0:
            LOGGER.error(f"Connection failed! Reason {reason_code}")

    @no_type_check
    # Ignoring type check since intentionally violating Liskov substitution
    def on_publish(
        self,
        client: mqtt.Client,
        userdata: dict[str, Any],
        mid: int,
        reason_code: mqtt.ReasonCode,
        properties: mqtt.Properties | None,
    ) -> None:
        """Is the function invoked once a message is published to a topic via this client.

        :param client: the actual client instance
        :param userdata: userdata passed to the call
        :param mid: message id
        :param reason_code: the reason code that was received
        :param properties: any properties passed
        """
        _, _, _, _ = client, userdata, reason_code, properties
        LOGGER.info(f"Published message with mid: {mid!s}")

    def publish_alarm(self, error: Exception, message: dict[str, Any]) -> dict[str, Any]:
        """Publishes an alarm to an MQTT topic.

        :param error: An error that occurred
        :param message: The message on which the error occurred
        :return: The alarm generated in the form below
        """
        alarm = {
            "error_type": str(type(error)),
            "error_message": str(error),
            "on_publish": str(message),
            "timestamp": time.time(),
            "service": "file-watcher",
        }

        self.publish(self.configuration.alarm_topic, json.dumps(alarm))

        return alarm

    def publish_default(self, message: str):
        LOGGER.info(f"Publishing message {message} to {self.configuration.output_topic}")
        return self.publish(self.configuration.output_topic, message)

    def run(self) -> None:
        """Runs the main loop while connecting to the configuration hostname and port.

        :return: None
        """
        LOGGER.info(f"Connection parameters host: {self.configuration.hostname} port: {self.configuration.port}")
        self.connect(self.configuration.hostname, self.configuration.port, 60)

        self.loop_forever(retry_first_connection=False)
