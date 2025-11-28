"""Settings module to hold BaseSettings pydantic class and construct params from environment vars."""

import urllib.parse

from mqtt_client.mqtt_config import MqttConfiguration
from pydantic import Field
from pydantic_core import MultiHostUrl
from pydantic_settings import BaseSettings

POSTGRES_SCHEME = "postgresql+psycopg2"


class Settings(BaseSettings):
    """A settings container from environment variables."""

    DB_HOST: str = Field(alias="DB_HOSTNAME", default="localhost")
    DB_PORT: int = Field(alias="DB_PORT", default=5432)
    DB_NAME: str = Field(alias="DB_NAME", default="smartlabdb")
    DB_USER: str = Field(alias="DB_USER", default="smartlab")
    DB_PASSWORD: str = Field(alias="DB_PASSWORD", default="root")
    FILE_STORAGE: str = Field(alias="FILE_STORAGE", default="./files")
    MQTT_HOSTNAME: str = Field(alias="MQTT_HOSTNAME", default="127.0.0.1")
    MQTT_PORT: int = 1883
    MQTT_INPUT_TOPICS: list[str] = ["grower_counter", "grower_weights"]
    MQTT_OUTPUT_TOPIC: str = "images"
    MQTT_ALARM_TOPIC: str = "alarm"

    def get_postgres_dsn(self) -> str:
        """Generates a fully qualified PostgresDSN from settings.

        :return: A string host URL PostgresDSN
        """
        return str(
            MultiHostUrl.build(
                scheme=POSTGRES_SCHEME,
                username=self.DB_USER,
                password=urllib.parse.quote_plus(self.DB_PASSWORD),
                host=self.DB_HOST,
                port=self.DB_PORT,
                path=self.DB_NAME,
            )
        )

    def get_mqtt_config(self) -> MqttConfiguration:
        """Returns an MqttConfiguration structured object for use.

        :return: MqttConfiguration
        """
        return MqttConfiguration(
            input_topics=self.MQTT_INPUT_TOPICS,
            output_topic=self.MQTT_OUTPUT_TOPIC,
            alarm_topic=self.MQTT_ALARM_TOPIC,
            hostname=self.MQTT_HOSTNAME,
            port=self.MQTT_PORT,
        )


class MsSettings(BaseSettings):
    """Contains configuration for Microsoft SSO."""

    MS_CLIENT_ID: str | None = None
    MS_CLIENT_SECRET: str | None = None
    MS_SECRET_KEY: str | None = None
    MS_TENANT: str | None = None


SETTINGS = Settings()
MS_SETTINGS = MsSettings()
