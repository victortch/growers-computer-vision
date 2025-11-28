"""A module containing a message processor classes."""

import json
import logging
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import cv2
from const import DEVICE, TEST_TF, ker4
from numpy import average
from PIL import Image
from ressnet_regressor import ResNetRegressor, load_checkpoint
from torch import no_grad
from utils.vision import keep_isolated, make_crop

DEFAULT_IOU_THRESHOLD = 0.0001


LOGGER = logging.getLogger()
logging.basicConfig(format="%(asctime)s %(levelname)-8s %(message)s", level=logging.INFO, datefmt="%Y-%m-%d %H:%M:%S")


class MessageProcessor(ABC):
    """An abstract class defining the contract for the MessageProcessors."""

    @abstractmethod
    def process_message(self, message: dict[str, Any]) -> str | int:
        """An abstract method for message processing.

        :param message: The message received
        :return: A dictionary containing the result
        """


class WeightEstimatorProcessor(MessageProcessor):
    """A concrete message processor for YOLO model inference."""

    def __init__(self, location: Path, iou_threshold: float = DEFAULT_IOU_THRESHOLD, max_dim: int = 460) -> None:
        """Constructor for the inference processor.

        :param location: Denotes the path to the weights to be loaded by RessNetRegressor.
        """
        self.model = ResNetRegressor().to(DEVICE)
        load_checkpoint(str(location), self.model)
        self.model.eval()
        self.iou_threshold = iou_threshold
        self.max_dim = max_dim

    def process_message(self, message: dict[str, Any]) -> str:
        """A processing function passed to MqttProcessor to process each message.

        :param message: The initial message from the topic
        :return: The modified message with additional grower_counter field
        :raises: @KeyError if location key is not found inside the message
                 @YOLO model thrown exceptions which should be considered dynamic depending on library version
        """
        # Intentionally not using message.get since I do not want a None value if the key is missing,
        # but would rather have a thrown exception to be handled by the MqttProcessor

        file_location = message["location"]
        larvae_locations = message["larvae_locations"]

        LOGGER.info(f"Reading image from {file_location}")

        image = cv2.imread(file_location)

        larvae_weights = self.process_larvae_weights(image, larvae_locations)

        LOGGER.info(f"Inferred larvae weights: {larvae_weights}")
        if not larvae_weights:
            LOGGER.warning("No larvae weights inferred — defaulting to 0.0")
            avg_weight = 0.0
        else:
            avg_weight = average(larvae_weights)
            if not (avg_weight == avg_weight):
                LOGGER.warning("Average larvae weight was NaN — defaulting to 0.0")
                avg_weight = 0.0
        message["larvae_weights"] = avg_weight

        return json.dumps(message)

    def process_larvae_weights(self, image: cv2.typing.MatLike, larvae_locations: list[list[int]]) -> list[int]:
        removed_larvae = 0
        result = []

        LOGGER.info("Isolating overlapping larvae")
        boxes, removed = keep_isolated(larvae_locations, self.iou_threshold)
        removed_larvae += removed

        LOGGER.info(f"Isolated number of larvae {removed_larvae}")
        if not boxes:
            return []

        # 2) per-box  →  crop + mask → CNN prediction ------------------------
        for box in boxes:
            LOGGER.info(f"Isolating box {box}")
            x1, y1, x2, y2, crop = make_crop(
                image,
                box,
                self.max_dim,
                max_iters=10,
                color_thrs=20.0,
                ker4=ker4,
                k_win=14,
                rgb_thr=120,
            )

            if crop is None:  # make_crop returned “skip”
                removed_larvae += 1
                continue

            # send through CNN
            LOGGER.info("Converting color of crop")
            crop_rgb = cv2.cvtColor(crop, cv2.COLOR_BGR2RGB)
            tensor = TEST_TF(Image.fromarray(crop_rgb)).unsqueeze(0).to(DEVICE)
            with no_grad():
                LOGGER.info("Running inference")
                predicted_weight = float(self.model(tensor).cpu().item())
                LOGGER.info(f"Predicted weight {predicted_weight}")

            # bookkeeping
            result.append(predicted_weight)

        return result
