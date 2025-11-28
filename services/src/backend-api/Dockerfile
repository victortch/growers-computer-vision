FROM --platform=linux/amd64 python:3.12.6-slim

WORKDIR /backend-api

COPY . /backend-api

RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r /backend-api/requirements/requirements.txt

EXPOSE 8000

CMD ["python", "src/main.py"]
