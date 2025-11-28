"""A dataclass to hold configuration of MQTT parameters."""

from dataclasses import dataclass

LOCALHOST = "127.0.0.1"
DEFAULT_ALARM_TOPIC = "alarms"


@dataclass
class MqttConfiguration:
    """A dataclass to hold configuration of MQTT parameters."""

    input_topics: list[str]
    output_topic: str
    alarm_topic: str = DEFAULT_ALARM_TOPIC
    username: str | None = None
    password: str | None = None
    port: int = 1883
    hostname: str = LOCALHOST
