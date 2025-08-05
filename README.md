## Central Server - Dynamic Autonomic IoT Edge Implementation

## Description
This application is designed with a micro service architecture in mind even though there is only one microservice at the moment, subsequent services can be added to the services folder and this can separately be deployed.

The data_warehouse micro service is Flask application that serves as an API that houses all data generated from the connecting edge devices (Edge nodes and Sensors/Core devices) as well as the algorithm that determines the best egde node for sensor/core devices to connect to at a given time. The entry point of this micro service is a simple web page that shows the current state of devices in the autonomic IoT edge implentation.

## Usage
A detailed documentation of the API can be found [here](https://documenter.getpostman.com/view/7312569/2sAYHwKjkZ#d84f7e87-5f47-4595-bc4f-98407a1ddbf4)

## Deployment
This application is containerised and deployed on an EC2 instance on AWS.
To redeploy the application on another AWS account follow the steps below; <br/>
[] Create and EC2 instance on AWS <br/>
[] Create a role in the IAM console with full AmazonDynamoDBFullAccess and AmazonS3FullAccess permission and attach the role to the EC2 instance<br/>
[] SSH unto the EC2 instance using the key pair you created while creating the EC2 instance with the command below. Ensure you modify the `key_pair`, `ec2_user` and the `public IP` to match that of your EC2 instance
```shell
ssh -i key_pair.pem ec2-user@12.471.143.263
```
[] Install docker and git on the instance<br/>
[] Clone this repository to the root directory of the instance
```shell
git clone https://gitlab-comp.ulster.ac.uk/btiic/rp6/dynamic-iot-edge/central_system.git
```
[] Change the directory to the `data_warehouse` micro service using the command below
```shell
cd central_system/services/data_warehouse
```
[] Build the application using the docker command below
```shell
docker build -t central_server .
```
[] Use the command below to run the docker image in background mode
```shell
docker run -p 80:5001 -d --restart unless-stopped -e AWS_DEFAULT_REGION=eu-west-2 central_server 
```
[] Visit the public IP address of your EC2 instance and you should the application live.<br/>

[] To stop the application use the commands below to get the container ID and then stop the container using its ID
```shell
docker ps -a
```
```shell
docker stop <container ID>
```

## Authors and acknowledgment
Developed with ❤️ by <b>Ganiu Akowanu</b> for <b>BT Ireland Innovation Centre</b> as a subset of an entire research project under the supervision of <b>Andrew Ennis</b>.

