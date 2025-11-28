FROM --platform=linux/amd64 nvidia/cuda:12.5.1-cudnn-runtime-ubuntu22.04

RUN apt update
RUN apt install python3 python3-pip -y
RUN apt-get install libgl1 -y
RUN apt-get install libglib2.0-0 -y

WORKDIR /grower_counter_service

COPY . /grower_counter_service

RUN pip install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r /grower_counter_service/requirements/requirements.txt

ENTRYPOINT ["python3", "src/main.py"]
