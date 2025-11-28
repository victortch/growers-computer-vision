FROM --platform=linux/amd64 python:3.12.6-slim

WORKDIR /notification-service

COPY ./requirements /notification-service/requirements
COPY ./src /notification-service/src

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r /notification-service/requirements/requirements.txt

WORKDIR /notification-service/src

ENTRYPOINT ["python3", "main.py"]
