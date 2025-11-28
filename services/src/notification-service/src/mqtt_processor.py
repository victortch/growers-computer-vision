# Ignoring too many arguments lint, because overrides of paho.mqtt callbacks require them
# ruff: noqa: PLR0913

"""A class that inherits mqtt.Client and wraps logic to read and write to MQTT topics via configuration.

It is also possible to pass a processing function between each message.
The class reads @MqttConfiguration and configures connection params, topics and processing according to it.
"""

import logging
import os
import time
import typing
import uuid
from typing import Any

import paho.mqtt.client as mqtt
from google.api_core.exceptions import GoogleAPICallError, RetryError
from google.cloud import pubsub_v1
from mqtt_config import MqttConfiguration

logging.basicConfig(level=logging.INFO)
LOGGER = logging.getLogger()
pubsub_publisher = pubsub_v1.PublisherClient()

MQTT_ALARM_TOPIC = os.getenv("MQTT_ALARM_TOPIC", "alarm")
PUBSUB_ALARM_TOPIC = os.getenv("MQTT_ALARM_TOPIC", "smartlab_alarms")

CLOUD_PROJECT_ID = os.getenv("GOOGLE_CLOUD_PROJECT_ID", "nsk-dev-smartlab-pbpd")


def publish_to_pubsub(topic: str, message: mqtt.MQTTMessage, retries: int = 3, delay: int = 2) -> None:
    """Publish a message to a Google Cloud Pub/Sub topic.

    Args:
        topic (str): The Pub/Sub topic to publish to.
        message (mqtt.MQTTMessage): The MQTT message containing the payload to publish.
        retries (int): Times to retry
        delay (int): seconds to delay

    """
    cloud_topic_path = pubsub_publisher.topic_path(CLOUD_PROJECT_ID, topic)
    attempt = 0
    while attempt <= retries:
        try:
            # Attempt to publish the message
            pubsub_publisher.publish(cloud_topic_path, message.payload)
            logging.info(f"Message published successfully to {cloud_topic_path}")
            break  # Break the loop if successful

        except (GoogleAPICallError, RetryError):
            attempt += 1
            logging.exception("Error publishing message:. Attempt {attempt} of {retries}.")

            if attempt > retries:
                logging.exception(f"Max retries reached. Failed to publish message to {cloud_topic_path}.")
                raise  # Optionally re-raise the exception after max retries

            # Exponential backoff before retrying
            time.sleep(delay)
            delay *= 2


class MqttProcessor(mqtt.Client):
    """A processor class that acts as an MqttClient with predefined callbacks."""

    def __init__(self, client_id: str, configuration: MqttConfiguration) -> None:
        """A parameter constructor of the MqttProcessor class.

        :param client_id: The client id to assign to the Client
        :param configuration: An instance of type MqttConfiguration that contains client config
        :param message_processor: An instance of a MessageProcessor class responsible for processing messages
        """
        unique_client_id = self.generate_random_client_id(client_id)
        super().__init__(client_id=unique_client_id, callback_api_version=mqtt.CallbackAPIVersion.VERSION2)
        self.configuration = configuration

    @staticmethod
    def generate_random_client_id(client_id: str) -> str:
        """Generates a random client_id from the user passed client_id by appending uuid after it.

        :param client_id: The initial client id
        :return: A string in the format {client_id}_{uuid}
        """
        return f"{client_id}_{uuid.uuid4()}"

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

        LOGGER.info(f"Processing msg: {msg.payload}")

        topic_mapping = {
            MQTT_ALARM_TOPIC: PUBSUB_ALARM_TOPIC,
        }

        mqtt_topic = msg.topic
        if mqtt_topic in topic_mapping:
            pubsub_topic = topic_mapping[mqtt_topic]
            publish_to_pubsub(pubsub_topic, msg, 3, 2)
        else:
            LOGGER.error("No mapping found for MQTT topic: %s", mqtt_topic)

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
        LOGGER.info(f"Published message with mid: {mid!s}")

    def run(self) -> None:
        """Runs the main loop while connecting to the configuration hostname and port.

        :return: None
        """
        LOGGER.info(f"Connection parameters host: {self.configuration.hostname} port: {self.configuration.port}")
        self.connect(self.configuration.hostname, self.configuration.port, 60)

        LOGGER.info(f"Subscribing to topic {self.configuration.alarm_topic}")
        self.subscribe(self.configuration.alarm_topic, 0)

        LOGGER.info("Starting event loop..")
        self.loop_forever(retry_first_connection=True)
