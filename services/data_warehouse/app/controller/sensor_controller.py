from flask import jsonify
from botocore.exceptions import ParamValidationError, ClientError
import boto3
from ..util import random_string_generator, deserialize_dynamo_object
from datetime import datetime

client = boto3.client('dynamodb')

def add_container(data):
  if not data:
    return jsonify({'error': "Please provide the sensor details"}), 400

  try:
    existing_sensor = client.scan(
      TableName='sensors',
      FilterExpression="sensor_id = :id",
      ExpressionAttributeValues={ ":id": {"S": data['sensorId']} }
    )
  except ClientError as e:
    return jsonify({'error': f"DynamoDB error: {str(e)}"}), 500
  
  if not len(existing_sensor['Items']):
    return jsonify({'error': "Invalid sensor ID"}), 400

  # Validate if mac_address exists
  cont_response = client.scan(
    TableName='sensorContainers',
    FilterExpression="mac_address = :mac_address OR sensor_id = :sensor_id",
    ExpressionAttributeValues={':mac_address': {'S': data['macAddr']}, ':sensor_id': {'S': data['sensorId']}}
  )

  if len(cont_response['Items']):
    existing_containers = cont_response['Items']
    
    # Deserialize existing container data
    existing_mac = existing_containers[0].get('mac_address', {}).get('S', '')
    existing_sensor_id = existing_containers[0].get('sensor_id', {}).get('S', '')

    if existing_mac == data['macAddr'] and existing_sensor_id != data['sensorId']:
      return jsonify({'error': "Mac address already exists"}), 400
    elif existing_sensor_id == data['sensorId'] and existing_mac != data['macAddr']:
      return jsonify({'error': "Sensor ID already exists"}), 400

    
  modifiedAt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
  # build up dynamo Object list of strings
  container_list = [{'S': c} for c in data.get('containers', [])]

  dynamoJson = {
    'mac_address': {'S': data['macAddr']},
    'sensor_id': {'S': data['sensorId']},
    'date_modified': {'S': modifiedAt},
    'containers': {'L': container_list},
  }

  response = client.put_item(
    TableName='sensorContainers',
    Item=dynamoJson
  )

  return jsonify({'message': "Container added successfully", 'response': response}), 201


def get_containers(mac_addresses, sensor_id):
  if sensor_id:
    filter_expression = "sensor_id = :sensor_id"
    expression_attribute_values = {":sensor_id": {'S': sensor_id}}
  else:
    # Dynamically generate filter expression for multiple MAC addresses
    filter_expression_parts = [f"mac_address = :mac{i}" for i in range(len(mac_addresses))]
    filter_expression = " OR ".join(filter_expression_parts)
    expression_attribute_values = {f":mac{i}": {'S': mac} for i, mac in enumerate(mac_addresses)}

  try:
    response = client.scan(
      TableName='sensorContainers',
      FilterExpression=filter_expression,
      ExpressionAttributeValues=expression_attribute_values
    )
  except Exception as e:
    return jsonify({'error': f"DynamoDB error: {str(e)}"}), 500

  items = deserialize_dynamo_object(response.get('Items', []))

  return jsonify(items)
