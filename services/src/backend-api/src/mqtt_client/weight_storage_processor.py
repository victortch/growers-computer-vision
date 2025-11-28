import json
import logging
from typing import Any

from database import get_db
from sample.models import Sample, SampleImage
from sample.repository import update_average_weight_for_sample, update_image_with_generated_weight

from mqtt_client.message_processor import EntityNotFoundError, MessageProcessor

LOGGER = logging.getLogger()


class WeightStorageProcessor(MessageProcessor):
    """A concrete message processor for Weight model inference."""

    def process_message(self, message: dict[str, Any]) -> dict | None:
        """A processing function passed to MqttProcessor to process each message.

        :param message: The initial message from the topic
        :return: The modified message with additional grower_counter field
        :raises: @KeyError if location key is not found inside the message
                 @YOLO model thrown exceptions which should be considered dynamic depending on library version
        """
        # Intentionally not using message.get since I do not want a None value if the key is missing,
        # but would rather have a thrown exception to be handled by the MqttProcessor

        image_id = message["image_id"]
        sample_id = message.get("sample_id", "")
        is_last = bool(message.get("last_image"))
        session_gen = get_db()

        with next(session_gen) as session:
            image = session.get(SampleImage, image_id)
            sample = session.get(Sample, sample_id)

            if not image or not sample:
                error = f"No image or sample found! Sample id: {sample_id}. Image id: {image_id} Skipping payload."
                LOGGER.error(error)
                raise EntityNotFoundError(error)

            update_image_with_generated_weight(session, image, message.get("larvae_weights"))

            if is_last:
                update_average_weight_for_sample(session, sample)

        return message
