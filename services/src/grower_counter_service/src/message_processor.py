"""A module containing a message processor classes."""

import json
from abc import ABC, abstractmethod
from dataclasses import asdict
from pathlib import Path
from typing import Any

import cv2
import numpy as np
from quality_check import (
    QualityCheckResult,
    filter_boxes_inside_plate,
    read_image_bgr,
    run_quality_check,
)
from size_processing_functions import (
    convert_non_ascending_rgb_to_black,
    convert_to_binary,
    draw_contours_entire_image,
    full_masking,
    mask_outside_bounding_boxes,
)
from ultralytics import YOLO

DEFAULT_CONF_THRESHOLD = 0.26

import logging

LOGGER = logging.getLogger()
logging.basicConfig(
    format='%(asctime)s %(levelname)-8s %(message)s',
    level=logging.INFO,
    datefmt='%Y-%m-%d %H:%M:%S')


class MessageProcessor(ABC):
    """An abstract class defining the contract for the MessageProcessors."""

    @abstractmethod
    def process_message(self, message: dict[str, Any]) -> str | int:
        """An abstract method for message processing.

        :param message: The message received
        :return: A dictionary containing the result
        """


class YoloInferenceProcessor(MessageProcessor):
    """A concrete message processor for YOLO model inference."""

    def __init__(
        self,
        model_location: Path,
        conf_threshold: float = DEFAULT_CONF_THRESHOLD,
        model: YOLO | None = None,
    ) -> None:
        """Constructor for the inference processor.

        :param model_location: Denotes the path to the model to be loaded by YOLO
        """
        self.model = model if model is not None else YOLO(model_location)
        self.conf_threshold = conf_threshold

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

        LOGGER.info(f"Reading image from {file_location}")

        image = read_image_bgr(file_location)

        quality_check_result = self.run_quality_check(image)
        message.update(
            {
                "quality_check_passed": quality_check_result.passed,
                "quality_check_issues": quality_check_result.issues,
            }
        )

        if not quality_check_result.passed or quality_check_result.center is None or quality_check_result.radius is None:
            message["quality_check_message"] = (
                "❌ Image failed quality checks. Please address the issues and resubmit."
            )
            message["quality_check_details"] = asdict(quality_check_result)
            return json.dumps(message)

        larvae_locations = self.get_larvae_locations(
            image, quality_check_result.center, quality_check_result.radius
        )
        contour_sizes, contour_centers = self.get_larvae_contours(image, larvae_locations)

        message["larvae_locations"] = larvae_locations
        message["larvae_count"] = len(larvae_locations)
        # message["contour_centers"] = contour_centers
        message["contour_sizes"] = sum(contour_sizes) / 244904
        message["plate_center"] = quality_check_result.center
        message["plate_radius"] = quality_check_result.radius

        return json.dumps(message)

    def get_larvae_locations(
        self,
        image: cv2.typing.MatLike,
        plate_center: tuple[float, float],
        plate_radius: float,
    ) -> list[list[float]]:
        """Invokes the YOLO algorithm to detect larvae location and returns a list of coordinates for larvae bboxes.

        :param image: a cv2 image
        :return: list of bboxes
        """
        LOGGER.info("Extracting larvae locations from image")
        results = self.model(image, conf=self.conf_threshold)
        LOGGER.info("Larvae locations extracted")

        if len(results[0].boxes):
            boxes_xyxy = results[0].boxes.xyxy.cpu().numpy()
        else:
            boxes_xyxy = np.empty((0, 4), dtype=float)

        filtered_boxes = filter_boxes_inside_plate(boxes_xyxy, plate_center, plate_radius)
        return filtered_boxes.tolist()

    @staticmethod
    def run_quality_check(image: cv2.typing.MatLike) -> QualityCheckResult:
        """Run the full quality check pipeline."""

        return run_quality_check(image)

    @staticmethod
    def get_larvae_contours(image: cv2.typing.MatLike, larvae_locations: list[list[float]]) \
            -> tuple[list[float], list[tuple[int, int]]]:
        """Generates larvae contours by using color shifting and larvae bboxes and calculates larvae surface area.

        :param image: cv2 image
        :param larvae_locations: bboxes for larvae locations
        :return: A tuple showing the contour sizes of each larva and their center coordinates
        """
        LOGGER.info("Extracting larvae contours")
        processed_img = mask_outside_bounding_boxes(image, larvae_locations)
        processed_img = convert_non_ascending_rgb_to_black(processed_img)

        binary_img = convert_to_binary(processed_img)
        binary_matrix = cv2.cvtColor(binary_img, cv2.COLOR_BGR2GRAY)
        mask = full_masking(binary_matrix)
        binary_img[mask] = [0, 0, 0]

        LOGGER.info("Extracting larvae centers and sized")
        contour_centers, contour_sizes = draw_contours_entire_image(binary_img)

        return contour_sizes, contour_centers
