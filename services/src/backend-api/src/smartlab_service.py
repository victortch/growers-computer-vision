"""Contains the SmartLab service definition."""

import logging
from typing import ClassVar

import uvicorn
from database import DB_ENGINE
from exception import validation_exception_handler
from fastapi import APIRouter, FastAPI
from fastapi.exceptions import RequestValidationError
from mqtt import MQTT_PROCESSOR
from sample.models import CrateCategory, Sample, SampleImage
from recipe.models import Recipe
from sqlalchemy.dialects.postgresql import ENUM
from sqlmodel import Session, select
from starlette.middleware.cors import CORSMiddleware
from tenacity import after_log, before_log, retry, stop_after_attempt, wait_fixed

LOGGER = logging.getLogger(__name__)


class SmartLabService:
    """A wrapper class for fast API service and standard handlers."""

    DEFAULT_ORIGINS: ClassVar[list[str]] = ["https://test.smartlab.nasekomo.local", "https://smartlab.nasekomo.local"]
    DB_PING_RETRY_SECONDS = 10
    DB_PING_RETRY_ATTEMPTS = 10

    def __init__(self, title: str, host: str = "127.0.0.1", port: int = 8000, middleware: list | None = None) -> None:
        """Initializes the service by creating a FastAPI instance, adds necessary middleware and handlers.

        :param title: The title of the API
        :param host: The host to run the API on
        :param port: The port to respond to
        :param middleware: List of middleware to apply to FastAPI
        """
        self.api = FastAPI(title=title, middleware=middleware or [])

        self.mqtt_client = MQTT_PROCESSOR

        # Ignoring arg-type since we need to add a concrete error handler
        self.api.add_exception_handler(RequestValidationError, validation_exception_handler)  # type: ignore[arg-type]

        self.host = host
        self.port = port

        self.api.add_middleware(
            CORSMiddleware,
            allow_origins=[self.DEFAULT_ORIGINS],
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    def register_routers(self, routers: dict[str, APIRouter]) -> None:
        """Registers the provided routers in the API.

        :param routers: The routers to register.
        :return: None
        """
        for route, router in routers.items():
            self.api.include_router(router, prefix=f"/api/{route}", tags=["route"])

    @retry(
        stop=stop_after_attempt(DB_PING_RETRY_ATTEMPTS),
        wait=wait_fixed(DB_PING_RETRY_SECONDS),
        before=before_log(LOGGER, logging.INFO),
        after=after_log(LOGGER, logging.WARNING),
    )
    def __init_db(self) -> None:
        """Initializes the database by creating a session and running create all on all models.

        :return: None
        """
        try:
            with Session(DB_ENGINE) as session:
                session.exec(select(1))

                sample_category_enum = ENUM(CrateCategory, name="crate_category_type", create_type=True)
                sample_category_enum.create(DB_ENGINE, checkfirst=True)
                Sample.metadata.create_all(DB_ENGINE)
                SampleImage.metadata.create_all(DB_ENGINE)
                Recipe.metadata.create_all(DB_ENGINE)
        except Exception:
            LOGGER.exception("Database could not be initialized")
            raise

    def start(self) -> None:
        """Initializes the database and runs the uvicorn server. Use as entrypoint.

        :return: None
        """
        self.__init_db()

        self.mqtt_client.run()

        uvicorn.run(self.api, host=self.host, port=self.port, forwarded_allow_ips="*")
