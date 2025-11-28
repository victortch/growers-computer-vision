"""Contains utilities for database queries and transformation of files to be used by the router for samples and images."""

import logging
import uuid
from typing import Any

from database import DB_SESSION
from fastapi import UploadFile
from path_service.path_service import store_file_to_normalized_path
from sqlalchemy import func
from sqlalchemy.exc import SQLAlchemyError
from sqlmodel import select

from sample.models import Sample, SampleImage

LOGGER = logging.getLogger(__name__)


def update_image_with_generated_values(
        session: DB_SESSION, image: SampleImage, values: dict[str, Any], crate_weight: float
) -> None:
    """Update sample image with generated AI values.

    :param session: The db session to utilize
    :param image: The SampleImage to update
    :param values: The value dictionary to use
    :param crate_weight: The weight of the sample image crate
    :return: Returns the SAME image with updated values
    """
    ai_larvae_count = values.get("larvae_count", 0)
    image_weight = max(image.weight, 0.0000001)

    image.ai_larvae_count = ai_larvae_count
    image.inferred_crate_count = round(crate_weight * ai_larvae_count / image_weight)

    locations = values.get("larvae_locations")
    image.larvae_locations = locations
    image.ai_larvae_locations = locations

    try:
        session.add(image)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        LOGGER.exception("Failed to store image count and locations")


def update_average_larvae_for_sample(session: DB_SESSION, sample: Sample) -> None:
    """Updates the average larvae for a sample using the formula: sum(image.ai_larvae_count) * sample.crate_weight / sum(image.weight).

    @param session: The db session to use
    @param sample: The sample for which to perform the calculation
    @return: None
    """
    avg_larvae = (
            session.exec(
                select(func.sum(SampleImage.ai_larvae_count) * Sample.crate_weight / func.sum(SampleImage.weight))
                .join(SampleImage, Sample.id == SampleImage.sample_id)  # type: ignore[arg-type]
                .where((Sample.id == sample.id) & (SampleImage.valid == True))  # noqa: E712
                .group_by(Sample.id)  # type: ignore[arg-type]
            ).first()
            or 0
    )

    sample.avg_ai_larvae_count = round(avg_larvae) or None

    try:
        session.add(sample)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        LOGGER.exception("Failed to store image count and locations")


def update_image_with_generated_weight(
        session: DB_SESSION, image: SampleImage, image_weight: float | None
) -> None:
    """Update sample image with generated AI values.

    :param session: The db session to utilize
    :param image: The SampleImage to update
    :param image_weight: The weight of the sample image inferred
    :return: Returns the SAME image with updated values
    """
    if not image_weight:
        return

    image.ai_weight = image_weight

    try:
        session.add(image)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        LOGGER.exception("Failed to store image count and locations")


def update_average_weight_for_sample(session: DB_SESSION, sample: Sample) -> None:
    """Updates the average weight for a sample.

    @param session: The db session to use
    @param sample: The sample for which to perform the calculation
    @return: None
    """
    avg_weight = (
            session.exec(
                select(func.avg(SampleImage.ai_weight))
                .where((SampleImage.sample_id == sample.id) & (SampleImage.valid == True))  # noqa: E712
                .group_by(SampleImage.sample_id)  # type: ignore[arg-type]
            ).first()
            or 0
    )

    sample.avg_ai_weight = round(avg_weight, 7) or None

    try:
        session.add(sample)
        session.commit()
    except SQLAlchemyError:
        session.rollback()
        LOGGER.exception("Failed to calculate sample average weight")


def generate_sample_images(
        files: list[UploadFile] | None, body: dict[str, Any | list[dict[str, Any]]], sample: Sample
) -> list[SampleImage]:
    """Generates SampleImages from files and payload passed.

    @param files: The files for which sample images should be generated
    @param body: The body containing image key for the image weights
    @param sample: A sample which is used to fetch a normalized path for storing the image
    @return: A list of all SampleImages generated
    """
    sample_images: list[SampleImage] = []
    sample_image_weights = body.get("images")

    if type(sample_image_weights) is not list:
        return []

    if files is None or len(files) < 1:
        return sample_images

    for idx in range(len(files)):
        file = files[idx]
        image_id = uuid.uuid4()
        file_location = store_file_to_normalized_path(file=file, sample=sample, custom_suffix=str(image_id))

        image_url = f"/{image_id!s}"

        sample_image = SampleImage(
            location=str(file_location),
            id=image_id,
            url=image_url,
            original_name=file.filename,
            name=file_location.stem,
            weight=sample_image_weights[idx].get("weight", 0)
            if sample_image_weights[idx].get("name") == file.filename
            else 0,
            valid=True,
        )

        sample_images.append(sample_image)

    return sample_images


def generate_mqtt_image_payloads(sample_images: list[SampleImage], sample_id: str | uuid.UUID) -> list[dict[str, Any]]:
    """Generates MQTT payload from a sample image list.

    @param sample_images: The sample images array.
    @param sample_id: The sample id to which these images belong
    @return: A list of dicts containing image information to be sent via MQTT
    """
    mqtt_payloads = []

    for idx in range(len(sample_images)):
        sample_image = sample_images[idx]

        mqtt_payload = {
            "location": str(sample_image.location),
            "sample_id": str(sample_id),
            "image_id": str(sample_image.id),
            "last_image": bool(idx == len(sample_images) - 1),
        }

        mqtt_payloads.append(mqtt_payload)

    return mqtt_payloads
