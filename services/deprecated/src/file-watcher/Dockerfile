FROM --platform=linux/amd64 python:3.12.6-slim

WORKDIR /file-watcher

COPY ./requirements /file-watcher/requirements
COPY ./src /file-watcher/src

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r /file-watcher/requirements/requirements.txt

WORKDIR /file-watcher/src

ENTRYPOINT ["python3", "main.py"]
