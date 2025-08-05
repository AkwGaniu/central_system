
from flask import jsonify
from botocore.exceptions import ParamValidationError
import boto3
from ..util import random_string_generator
from datetime import datetime

client = boto3.client('dynamodb')

def create_sensor(data):
  if data:
    response = client.query(
      TableName='sensors',
      IndexName='sensor_name-index', 
      KeyConditionExpression='sensor_name = :sensor_name',
      ExpressionAttributeValues={':sensor_name': {'S': data['sensorName']}}
    )
    
    if response.get('Items'):
      return jsonify({'error': "Sensor name already exists"}), 400

    createdAt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dynamoJson = {
      'sensor_id': {'S': f'SEN_{random_string_generator(25)}'.upper()},
      'sensor_name': {'S': data['sensorName']},
      'date_created': {'S': createdAt}
    }

    createdAt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dynamoJson = {
      'sensor_id': {'S': f'SEN_{random_string_generator(25)}'.upper()},
      'sensor_name': {'S': data['sensorName']},
      'date_created': {'S': createdAt}
    }

    response = client.put_item(
      TableName='sensors',
      Item = dynamoJson,
      ReturnValues='NONE',
    )
    return jsonify(response)
  else:
    return jsonify({'error': "Please provide the sensor details"})
  

def create_edge_node(data):
  if data:
    response = client.query(
      TableName='edgeNodes',
      IndexName='edge_node_name-index',
      KeyConditionExpression='edge_node_name = :edge_node_name',
      ExpressionAttributeValues={':edge_node_name': {'S': data['edgeNodeName']}}
    )
    if response.get('Items'):
      return jsonify({'error': "Edge node already exists"}), 400

    createdAt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dynamoJson = {
      'edge_node_id': {'S': f'EDGE_{random_string_generator(25)}'.upper()},
      'edge_node_name': {'S': data['edgeNodeName']},
      'wap_ssid': {'S': data['wapSsid']},
      'ip_address': {'S': data['ipAddress']},
      'location_longitude': {'N': str(data['locationLongitude'])},
      'location_latitude': {'N': str(data['locationLatitude'])},
      'date_created': {'S': createdAt}
    }

    response = client.put_item(
      TableName='edgeNodes',
      Item = dynamoJson,
      ReturnValues='NONE',
    )
    return jsonify(response)
  else:
    return jsonify({'error': "Please provide the edge node details"})