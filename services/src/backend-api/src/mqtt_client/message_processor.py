from abc import ABC, abstractmethod
from typing import Any


class EntityNotFoundError(Exception):
    """Custom exception for entities that are not found inside the database."""


class MessageProcessor(ABC):
    """An abstract class defining the contract for the MessageProcessors."""

    @abstractmethod
    def process_message(self, message: dict[str, Any]) -> dict | None:
        """An abstract method for message processing.

        :param message: The message received
        :return: A dictionary containing the result
        """
