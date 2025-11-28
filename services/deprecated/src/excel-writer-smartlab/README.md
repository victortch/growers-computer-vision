## MQTT to EXCEL

Service that is responsible for getting SmartLab mqtt messages and to
load them to excel file.
### Internal dependencies
```
    'paho-mqtt~=2.1.0',
    'python-dotenv~=1.0.0',
    'pandas==2.2.3',
    'openpyxl==3.1.2'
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