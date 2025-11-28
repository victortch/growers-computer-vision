FROM --platform=linux/amd64 nvidia/cuda:12.5.1-cudnn-runtime-ubuntu22.04

ENV DEBIAN_FRONTEND=noninteractive

RUN apt update
RUN apt install software-properties-common -y
RUN add-apt-repository ppa:deadsnakes/ppa -y
RUN apt update
RUN apt install python3.12 python3.12-venv -y && python3.12 -m ensurepip


#RUN apt install python3 python3-pip -y
RUN apt-get install libgl1 -y
RUN apt-get install libglib2.0-0 -y

RUN update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.12 1



WORKDIR /grower_weights_service

COPY . /grower_weights_service

RUN pip3.12 install --no-cache-dir --upgrade pip && pip install --no-cache-dir -r /grower_weights_service/requirements/requirements.txt

ENTRYPOINT ["python3", "src/main.py"]
