# Ignoring too many arguments lint, because overrides of paho.mqtt callbacks require them
# ruff: noqa: PLR0913

"""A class that inherits mqtt.Client and wraps logic to read and write to MQTT topics via configuration.

It is also possible to pass a processing function between each message.
The class reads @MqttConfiguration and configures connection params, topics and processing according to it.
"""

import json
import logging
import time
import typing
import uuid
from typing import Any

import paho.mqtt.client as mqtt

from mqtt_client.message_processor import MessageProcessor
from mqtt_client.mqtt_config import MqttConfiguration
from utils import filtered_log_dict

logging.basicConfig(format="%(asctime)s %(levelname)-8s %(message)s", level=logging.INFO, datefmt="%Y-%m-%d %H:%M:%S")
LOGGER = logging.getLogger()


class MqttProcessor(mqtt.Client):
    """A processor class that acts as an MqttClient with predefined callbacks."""

    def __init__(self, client_id: str, configuration: MqttConfiguration,
                 message_processors: dict[str, MessageProcessor]) -> None:
        """A parameter constructor of the MqttProcessor class.

        :param client_id: The client id to assign to the Client
        :param configuration: An instance of type MqttConfiguration that contains client config
        :param message_processor: An instance of a MessageProcessor class responsible for processing messages
        """
        unique_client_id = self.generate_random_client_id(client_id)
        super().__init__(
            client_id=unique_client_id,
            callback_api_version=mqtt.CallbackAPIVersion.VERSION2,
        )
        self.configuration = configuration

        if not message_processors or not (
                all(isinstance(processor, MessageProcessor) for processor in message_processors.values())):
            error_message = "An incorrect MessageProcessor passed to MqttProcessor class"
            raise RuntimeError(error_message)

        LOGGER.info(f"Creating MqttProcessors with MessageProcessors: {message_processors}")
        self.message_processors = message_processors

    @staticmethod
    def generate_random_client_id(client_id: str) -> str:
        """Generates a random client_id from the user passed client_id by appending uuid after it.

        :param client_id: The initial client id
        :return: A string in the format {client_id}_{uuid}
        """
        return f"{client_id}_{uuid.uuid4()}"

    @typing.no_type_check
    def on_disconnect(
            self,
            client: mqtt.Client,
            userdata: dict[str, Any],
            disconnect_flags: mqtt.DisconnectFlags,
            reason_code: mqtt.ReasonCode,
            properties: mqtt.Properties,
    ) -> None:
        """Logs disconnection flags and reason code for disconnection."""
        _, _, _ = client, userdata, properties

        LOGGER.info(f"Disconnect flags {disconnect_flags}")
        LOGGER.info(f"Reason code: {reason_code}")

    @typing.no_type_check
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

        topics = list(self.message_processors.keys())

        LOGGER.info(f"Subscribing to topics {topics}")
        self.subscribe([(input_topic, 1) for input_topic in topics])

    @typing.no_type_check
    # Ignoring type check since intentionally violating Liskov substitution
    def on_message(self, client: mqtt.Client, userdata: dict[str, Any], msg: mqtt.MQTTMessage) -> None:
        """A function that is called on every message when a message is received.

        :param client: The actual client used
        :param userdata: any user data details
        :param msg: an MQTTMessage that contains the message data. See mqtt.MQTTMessage
        :return:
        """
        _, _ = client, userdata

        try:
            message = json.loads(msg.payload)

            LOGGER.info(f"Processing msg: {filtered_log_dict(message, exclude_keys=["larvae_locations"])}")
            message_processor = self.message_processors[msg.topic]
            processed_message = message_processor.process_message(message)

            LOGGER.info(
                f"Processed message result: {filtered_log_dict(processed_message, exclude_keys=["larvae_locations"])}")
        except Exception as e:
            self.publish_alarm(e, msg)
            LOGGER.exception(f"Cannot parse payload: {msg!s}")

    @typing.no_type_check
    # Ignoring type check since intentionally violating Liskov substitution
    def on_subscribe(
            self,
            client: mqtt.Client,
            userdata: dict[str, Any],
            mid: int,
            reason_code_list: list[mqtt.ReasonCode],
            properties: mqtt.Properties | None,
    ) -> None:
        """Is the function invoked once the client subscribes to a topic.

        :param client: the actual client instance
        :param userdata: userdata passed to the call
        :param mid: message id
        :param reason_code_list: a list of statuscode for the subscribe call
        :param properties: any properties passed
        :return: None
        """
        _, _, _ = client, userdata, properties
        LOGGER.info(f"Subscribed to topic: {mid!s} {reason_code_list!s}")

    @typing.no_type_check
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
        LOGGER.info(f"Published message with mid: {mid!s}. Received reason code {reason_code}")

    def publish_alarm(self, error: Exception, message: mqtt.MQTTMessage) -> dict[str, Any]:
        """Publishes an alarm to an MQTT topic.

        :param error: An error that occurred
        :param message: The message on which the error occurred
        :return: The alarm generated in the form below
        """
        alarm = {
            "error_type": str(type(error)),
            "error_message": str(error),
            "on_message": str(message.payload),
            "timestamp": time.time(),
            "service": "smartlab-backend-api",
        }

        self.publish(self.configuration.alarm_topic, json.dumps(alarm), qos=0)

        return alarm

    def run(self) -> None:
        """Runs the main loop while connecting to the configuration hostname and port.

        :return: None
        """
        LOGGER.info(f"Connection parameters host: {self.configuration.hostname} port: {self.configuration.port}")
        self.connect(self.configuration.hostname, self.configuration.port, 600)

        LOGGER.info("Starting event loop..")
        self.loop_start()
