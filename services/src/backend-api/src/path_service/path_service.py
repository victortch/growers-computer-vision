"""Utility service for generating file names and paths from Sample data."""

import logging
import shutil
import uuid
from pathlib import Path

from fastapi import UploadFile
from sample.models import Sample
from settings import SETTINGS

LOGGER = logging.getLogger()


def store_file_to_normalized_path(file: UploadFile, sample: Sample, custom_suffix: str | int) -> Path:
    """Stores a file to a normalized location.

    :param file: The UploadFile to store. We are only allowing FastAPI UploadFile since the intended use for the util
    are the endpoints from FastAPI
    :param sample: The Sample to utilize for data
    :param custom_suffix: A custom suffix that will be appended to the file name to control ordering
    :return: Returns the path where the uplaoded file is stored
    """
    file_location = generate_sample_image_location(file.filename, sample, custom_suffix)

    LOGGER.info(f"Creating directory if not exists {file_location.parent}")
    file_location.parent.mkdir(parents=True, exist_ok=True)

    with file_location.open("wb+") as file_object:
        LOGGER.info("Storing file..")
        shutil.copyfileobj(file.file, file_object)

    return file_location


def generate_sample_image_location(filename: str | None, sample: Sample, custom_suffix: str | int) -> Path:
    """Generates a path for an image by using Sample data and custom suffix.

    :param filename: The filename of the file
    :param sample: The sample to utilized for data such as creation time and crate_id
    :param custom_suffix: A custom suffix appended at the end of the filename
    :return: Returns the path generated
    """
    LOGGER.info(f"Generating image location for {filename} with custom suffix {custom_suffix}")
    if not filename:
        filename = f"{uuid.uuid4()!s}.jpg"

    file_original_name = Path(filename)

    new_filename = f"{sample.id}_{custom_suffix}{file_original_name.suffix}"

    file_location = Path(SETTINGS.FILE_STORAGE, sample.created_at.strftime("%Y-%m-%d"), sample.crate_id, new_filename)

    LOGGER.info(f"Generated location {file_location}")

    return file_location
