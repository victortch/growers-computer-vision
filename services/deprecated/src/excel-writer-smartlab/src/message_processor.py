"""A module containing a message processor classes."""

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any, List
from datetime import datetime, UTC
from pytz import timezone
import pandas as pd


class MessageProcessor(ABC):
    """An abstract class defining the contract for the MessageProcessors."""

    @abstractmethod
    def process_message(self, message: dict[str, Any]) -> str | int | None:
        """An abstract method for message processing.

        :param message: The message received
        :return: A dictionary containing the result
        """


class ExcelWriterProcessor(MessageProcessor):
    """A concrete message processor for YOLO model inference."""
    __default_columns = ["timestamp", "location", "larvae_count", "larvae_area"]
    __IMAGE_DISTANCE = 244904

    def __init__(self, destination_path: Path) -> None:
        """Constructor for the writer processor"""
        super()
        self.destination_path = destination_path

    def process_message(self, message: dict[str, Any]) -> None:
        """Save the MQTT message to an Excel file as a new row."""
        # Extract the relevant fields
        location = message.get("location", "")
        larvae_count: int = message.get("larvae_count", 0)
        contour_sizes: float = message.get("contour_sizes", 0.0)
        timestamp: str = message.get("timestamp", str(datetime.now(UTC)))

        # Check if the file exists
        if Path.exists(self.destination_path):
            dataframe = pd.read_excel(self.destination_path)
        else:
            dataframe = pd.DataFrame(columns=self.__default_columns)

        # Create a new row as a DataFrame
        dataframe = dataframe.dropna(how='any', axis="columns")
        new_row = pd.DataFrame(
            {
                "timestamp": [timestamp],
                "location": [location],
                "larvae_count": [larvae_count],
                "larvae_area": [contour_sizes / larvae_count],
            }
        )

        # Append the new row to the DataFrame using pd.concat
        dataframe = pd.concat([dataframe, new_row], ignore_index=True)

        # Save the DataFrame back to the Excel file
        dataframe.to_excel(self.destination_path, index=False)
