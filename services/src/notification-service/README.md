## Notification service

The notification service will be the second point of interaction between the edge and the
Cloud. This service will be utilized when near real-time communication is necessary. The
service will listen to predefined topics inside the MQTT broker deployed at the edge and
forward the events published to those topics to Cloud pub/sub where they will be processed
with as minimal latency as possible. All of those events will be kept as a history in order to be
utilized in analytics, machine learning flows and training.
### Internal dependencies
```
    "paho-mqtt~=2.1.0"
```

### Prerequisites

In order to run the JUSTFILE, you need to install just as well as have the correct Python binaries added to your path
Just installation: https://github.com/casey/just#installation

Required Python version: 3.12


### Installation

Below is an example of an initialization of the function
1. Build any internal dependency
2. Initialize the project
   ```sh
   just init
   ```
3. Use just to lint and test your function
   ```sh
   just lint
   just test
   ```
4. For a list of all available JUST commands run just
    ```sh
   just
   just --list
   ```
