"""This module defines the routes for Sample and SampleImage CRUD."""

import json
import logging
from collections.abc import Sequence
from datetime import UTC, date, datetime
from typing import Annotated
from uuid import UUID

from database import DB_SESSION
from fastapi import APIRouter, Depends, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from mqtt import MQTT_CLIENT
from sqlalchemy.orm import joinedload
from sqlmodel import func, select
from user_sso.models import User
from user_sso.routes import get_logged_user

from sample.models import (
    CrateCategory,
    Sample,
    SampleDashboardBase,
    SampleCreate,
    SampleImage,
    SampleImageRead,
    SampleImagesCreateResponse,
    SampleImageUpdate,
    SampleRead,
    SampleReadMany,
    SampleUpdate,
)
from sample.repository import (
    generate_mqtt_image_payloads,
    generate_sample_images,
    update_average_larvae_for_sample,
)

from stats.repository import (
    get_monthly_larvae_readings,
    get_today_total,
)
from stats.utils import (
    get_current_month_first_day,
    get_percent_change,
    get_previous_month_first_day,
)

SAMPLE_ROUTER = APIRouter()
IMAGE_ROUTER = APIRouter()

LOGGER = logging.getLogger(__name__)


# CRUD Operations for Sample
@SAMPLE_ROUTER.post("/", response_model=SampleRead)
def create_sample(sample: SampleCreate, session: DB_SESSION) -> Sample:
    """Route responsible for handling sample creation.

    :param sample: The sample data to create.
    :param session: The database session to use.
    :raises HTTP exception if changes cannot be committed to the database.
    :return: A sample object
    """
    db_sample = Sample.model_validate(sample)

    try:
        session.add(db_sample)
        session.commit()
        session.refresh(db_sample)
    except Exception as e:
        session.rollback()
        LOGGER.info(f"Sample could not be created {e}")
        raise HTTPException(status_code=400, detail="Error while creating sample") from e

    return db_sample



@SAMPLE_ROUTER.get("/dashboard")
def get_sample_dashboard_stats(session: DB_SESSION) -> SampleDashboardBase:
    """A route to fetch statistics regarding samples.

    :param session: The db session to use to fetch the data
    :return: A DashboardBase structure object containing current and weekly month totals and averages, as well
    as weekly data if simplified is False
    """
    """A route to fetch statistics regarding samples.

    :param session: The db session to use to fetch the data
    :param simplified: A variable controlling wether weakly data should be included.
    :return: A DashboardBase structure object containing current and weekly month totals and averages, as well
    as weekly data if simplified is False
    """
    last_month_total, last_month_average = get_monthly_larvae_readings(get_previous_month_first_day(), session)
    current_month_total, current_month_average = get_monthly_larvae_readings(get_current_month_first_day(), session)

    total_percent_change = get_percent_change(current_month_total.value, last_month_total.value)
    today_count = get_today_total(session)

    return SampleDashboardBase(
        today_total=today_count,
        current_month_total=current_month_total,
        monthly_percent_change_total=total_percent_change,
    )




@SAMPLE_ROUTER.get("/", response_model=SampleReadMany)
def read_samples(
        session: DB_SESSION,
        page: int = 0,
        size: int = 10,
        category_filter: CrateCategory | None = None,
        date_filter: date | None = None,
) -> SampleReadMany:
    """Route responsible for fetching many samples in a paginated fashion.

    :param session: The database session to use.
    :param page: The current page requested.
    :param size: The size of a single page.
    :param category_filter: Pass a enum to filter the records by category
    :param date_filter: Pass a date in format YYYY-MM-DD to get records for a specific date
    :return: A page of samples in the format of SampleReadMany
    """
    count_statement = select(func.count()).select_from(Sample)
    select_statement = select(Sample)

    if category_filter:
        select_statement = select_statement.where(Sample.category == category_filter)
        count_statement = count_statement.where(Sample.category == category_filter)

    if date_filter:
        select_statement = select_statement.where(func.date(Sample.created_at) == date_filter)
        count_statement = count_statement.where(func.date(Sample.created_at) == date_filter)

    count = session.exec(count_statement).one()
    offset = page * size
    has_next = ((page + 1) * size) < count

    # Ignoring attr-defined since desc() is a SQLAlchemy method rather than an attribute of Sample
    select_statement = (
        select_statement.options(joinedload(Sample.images))  # type: ignore[arg-type]
        .offset(offset)
        .limit(size)
        .order_by(Sample.created_at.desc())  # type: ignore[attr-defined]
    )

    samples = session.exec(select_statement).unique()

    return SampleReadMany(data=samples, count=count, page=page, size=size, has_next=has_next)


@SAMPLE_ROUTER.get("/{sample_id}", response_model=SampleRead)
def read_sample(sample_id: UUID, session: DB_SESSION) -> Sample:
    """Route responsible for reading a single sample.

    :param sample_id: The sample id to return data for
    :param session: The database session to use
    :raises HTTPException if sample with id provided is not found
    :return: Sample data if found
    """
    sample = session.get(Sample, sample_id)

    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    return sample


@SAMPLE_ROUTER.put("/{sample_id}", response_model=SampleRead)
def update_sample(sample_id: UUID, sample_data: SampleUpdate, session: DB_SESSION) -> Sample:
    """A route responsible for updating a single sample with optional values.

    :param sample_id: The sample id for the updated sample
    :param sample_data: The new data to be used
    :param session: The database session to be used
    :return: A sample object with the new information
    """
    sample = session.get(Sample, sample_id)
    new_validity = None

    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    for key, value in sample_data.dict().items():
        if key == "valid" and sample.valid != value:
            new_validity = value

        if value is not None:
            setattr(sample, key, value)

    sample.updated_at = datetime.now(tz=UTC)

    try:
        session.commit()
        session.refresh(sample)

        if new_validity is not None:
            update_average_larvae_for_sample(session, sample)
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=400, detail="Error while updating sample") from e

    return sample


@SAMPLE_ROUTER.delete("/{sample_id}", response_model=SampleRead)
def delete_sample(sample_id: UUID, session: DB_SESSION) -> Sample:
    """A route responsible for soft-deleting a sample.

    :param sample_id: The sample to invalidate.
    :param session: The database session to use.
    :return: The invalidated sample data
    """
    sample = session.get(Sample, sample_id)

    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    sample.valid = False

    try:
        session.commit()
        session.refresh(sample)
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=400, detail="Error while making sample invalid") from e

    return sample


@SAMPLE_ROUTER.post("/form", response_model=SampleImagesCreateResponse)
def create_sample_with_images(
        session: DB_SESSION,
        mqtt_client: MQTT_CLIENT,
        current_user: Annotated[User, Depends(get_logged_user)],
        files: list[UploadFile] | None = None,
        body: str = Form(...),
) -> SampleImagesCreateResponse:
    """A route responsible for handling multipart form file uploads for sample images.

    :param mqtt_client: The mqtt client dependency to send data to MQTT broker
    :param files: The files that are provided via the forma data.
    :param session: The database session to use.
    :param body: The body expected for the update. This body should have an images list containing
    :param current_user: The currently logged-in user which created the sample
    :return: A container for multiple images and their URLs once attached to the Sample
    """
    req_body = json.loads(body)
    req_body["larvae_dm_percent"] = round(100 - req_body["larvae_moisture_percent"], 2)
    req_body["frass_dm_percent"] = round(100 - req_body["frass_moisture_percent"], 2)
    sample = Sample.model_validate(req_body)
    sample.taken_by = current_user.email

    try:
        sample_images = generate_sample_images(files, req_body, sample)
        sample.images.extend(sample_images)
        session.add(sample)
        session.commit()

        update_average_larvae_for_sample(session, sample)
    except Exception as e:
        session.rollback()
        LOGGER.info(f"Sample could not be created {e}")
        raise HTTPException(status_code=400, detail="Error while creating sample") from e

    try:
        for payload in generate_mqtt_image_payloads(sample_images, sample.id):
            payload_str = json.dumps(payload)
            res = mqtt_client.publish(topic=mqtt_client.configuration.output_topic, payload=payload_str, qos=1).rc

            if res != 0:
                LOGGER.error(f"Response code received on {payload_str}: {res}")
    except Exception as e:
        LOGGER.exception("Images cannot be attached to sample object")
        raise HTTPException(status_code=400, detail="Error while creating sample image") from e

    return SampleImagesCreateResponse(sample_id=sample.id)


@SAMPLE_ROUTER.put("/form/{sample_id}", response_model=SampleImagesCreateResponse)
def update_sample_with_images(
        sample_id: UUID,
        session: DB_SESSION,
        mqtt_client: MQTT_CLIENT,
        files: list[UploadFile] | None = None,
        body: str = Form(...),
) -> SampleImagesCreateResponse:
    """A route responsible for handling multipart form file uploads for sample images.

    :param mqtt_client: The mqtt client dependency to send data to MQTT broker
    :param sample_id: The sample id to add the images to
    :param files: The files that are provided via the forma data.
    :param session: The database session to use.
    :param body: The body to utilize for the update
    :return: A container for multiple images and their URLs once attached to the Sample
    """
    sample = session.get(Sample, sample_id)
    update_data = json.loads(body)

    LOGGER.error(update_data)

    if update_data.get("larvae_moisture_percent", None) is not None:
        update_data["larvae_dm_percent"] = round(100 - update_data["larvae_moisture_percent"], 2)

    if update_data.get("frass_moisture_percent", None) is not None:
        update_data["frass_dm_percent"] = round(100 - update_data["frass_moisture_percent"], 2)

    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    for key, value in update_data.items():
        if value is not None and key != "images":
            setattr(sample, key, value)

    sample.updated_at = datetime.now(tz=UTC)

    try:
        for image in sample.images:
            image.inferred_crate_count = round(sample.crate_weight * (image.ai_larvae_count or 0) / image.weight)

        sample_images = generate_sample_images(files, update_data, sample)
        sample.images.extend(sample_images)
        session.add(sample)
        session.commit()

        update_average_larvae_for_sample(session, sample)
    except Exception as e:
        session.rollback()
        LOGGER.info(f"Sample could not be created {e}")
        raise HTTPException(status_code=400, detail="Error while creating sample") from e

    try:
        for payload in generate_mqtt_image_payloads(sample_images, sample.id):
            payload_str = json.dumps(payload)
            res = mqtt_client.publish(topic=mqtt_client.configuration.output_topic, payload=payload_str, qos=1).rc

            if res != 0:
                LOGGER.error(f"Response code received on {payload_str}: {res}")
    except Exception as e:
        LOGGER.exception("Images cannot be attached to sample object")
        raise HTTPException(status_code=400, detail="Error while creating sample image") from e

    return SampleImagesCreateResponse(sample_id=sample.id)


@SAMPLE_ROUTER.get("/{sample_id}/images", response_model=list[SampleImageRead])
def read_sample_images(sample_id: UUID, session: DB_SESSION) -> Sequence[SampleImage]:
    """Returns a list of all images for a sample.

    :param sample_id: The sample id.
    :param session: The database session to use.
    :raises HTTPException: if sample id not found
    :return: A list of images for the concrete sample
    """
    sample = session.get(Sample, sample_id)

    if not sample:
        raise HTTPException(status_code=404, detail="Sample not found")

    images = session.exec(select(SampleImage).where(SampleImage.sample_id == sample_id))

    return images.all()


@SAMPLE_ROUTER.get("/{sample_id}/images/{image_id}", response_class=FileResponse)
def read_sample_image(sample_id: UUID, image_id: UUID, session: DB_SESSION) -> FileResponse:
    """Returns a single image.

    :param sample_id: The sample id.
    :param session: The database session to use.
    :param image_id: The image id to return
    :raises HTTPException: if sample id not found
    :return: A list of images for the concrete sample
    """
    image = session.exec(
        select(SampleImage).where((SampleImage.sample_id == sample_id) & (SampleImage.id == image_id))
    ).first()

    if not image:
        raise HTTPException(status_code=404, detail="Sample image not found")

    return FileResponse(image.location)


@IMAGE_ROUTER.put("/{sample_image_id}")
def update_sample_image(
        sample_image_id: UUID, sample_image_data: SampleImageUpdate, session: DB_SESSION
) -> SampleImage:
    """Updates a sample image with the given body. Possible updates are validity and weight.

    @param sample_image_id: The id of the image to update
    @param sample_image_data: The non required values for validity and weight
    @param session: The database session to use
    @return: The updated sample image
    """
    image = session.get(SampleImage, sample_image_id)

    if not image:
        raise HTTPException(status_code=404, detail="Sample image not found")

    for key, value in sample_image_data.dict().items():
        if value is not None:
            setattr(image, key, value)

    try:
        sample = session.get(Sample, image.sample_id)

        if not sample:
            raise HTTPException(status_code=404,
                                detail="Sample not found")  # noqa: TRY301 Since I cant throw the check from an inner function

        image.inferred_crate_count = round(sample.crate_weight * (image.ai_larvae_count or 0) / image.weight)

        session.add(image)
        session.commit()
        session.refresh(image)

        update_average_larvae_for_sample(session, sample)
    except Exception as e:
        session.rollback()
        raise HTTPException(status_code=400, detail="Error while updating sample image") from e

    return image
