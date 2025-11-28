FROM --platform=linux/amd64 python:3.12.6-slim

WORKDIR /excel-writter-smartlab

COPY ./requirements /excel-writter-smartlab/requirements
COPY ./src /excel-writter-smartlab/src

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r /excel-writter-smartlab/requirements/requirements.txt


ENTRYPOINT ["python3", "src/main.py"]