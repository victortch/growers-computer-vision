import json
import logging
import shutil
import time
from datetime import UTC, datetime
from pathlib import Path

from mqtt_producer import MqttProducer
from watchdog.events import FileSystemEvent, PatternMatchingEventHandler

LOGGER = logging.getLogger()
LOGGER.setLevel(logging.INFO)


class ImageEventHandler(PatternMatchingEventHandler):
    MAX_RETRIES = 5
    FILE_COPY_INTERVAL = 2

    def __init__(self, mqtt_producer: MqttProducer, destination: Path, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.mqtt_publisher = mqtt_producer

        if not destination:
            raise Exception("Destination cannot be missing")

        if not mqtt_producer or not isinstance(mqtt_producer, MqttProducer):
            raise Exception("The producer class is missing or not of type MqttProducer")

        self.destination = destination

    def on_created(self, event: FileSystemEvent) -> None:
        event_time = datetime.now(UTC)
        LOGGER.info(f"Received event: {event}")
        payload = {}

        try:
            if event.is_directory or event.is_synthetic:
                return

            file_path = Path(str(event.src_path))

            if not file_path.exists() or not file_path.is_file():
                LOGGER.error(f"File path is not a file or doesnt exist: {file_path}")

            is_full = False
            retries = 0

            while not is_full and retries < self.MAX_RETRIES:
                retries += 1

                first_size = file_path.stat().st_size
                LOGGER.info(f"First size {first_size}")
                time.sleep(self.FILE_COPY_INTERVAL)
                second_size = file_path.stat().st_size
                LOGGER.info(f"Second size {second_size}")

                if first_size == second_size:
                    LOGGER.info("File finished uploading")
                    is_full = True

                if retries == self.MAX_RETRIES:
                    LOGGER.info("Max retries of 5 on interval 2 seconds reached. Skipping.. ")

            if not is_full:
                return

            current_date = event_time.strftime("%Y-%m-%d")

            dir_path = Path(self.destination, current_date)

            dir_path.mkdir(parents=True, exist_ok=True)

            new_file_path = Path(dir_path, file_path.name)

            shutil.copy(file_path, new_file_path)

            payload = {"timestamp": str(event_time), "location": str(new_file_path)}

            res = self.mqtt_publisher.publish_default(json.dumps(payload))
            res.wait_for_publish()
        except Exception as e:
            self.mqtt_publisher.publish_alarm(e, payload)
