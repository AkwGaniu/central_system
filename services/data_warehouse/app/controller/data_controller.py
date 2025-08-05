
from flask import jsonify
import boto3
from botocore.exceptions import ParamValidationError, ClientError
from boto3.dynamodb.conditions import Key
from datetime import datetime

from ..util import random_string_generator, deserialize_dynamo_object, update_entity_details, get_partition_keys, setRecordExpirationDate

client = boto3.client('dynamodb')

def add_edge_node_metric(data):
  try:
    if data:
      dynamoJson = {
        'metric_id': {'S': f'{(random_string_generator(30))}'.upper()},
        'edge_node_id': {'S': data['edge_node_id']},
        'performance_metrics': {
          'M': {
            'cpu_usage_%': {'N': str(data['performance_metrics']['cpu_usage_%'])},
            'ram_mem': {
              'M': {
                'total_mem': {'N': str(data['performance_metrics']['ram_mem']['total_mem'])},
                'available_mem': {'N': str(data['performance_metrics']['ram_mem']['available_mem'])},
                'used_mem': {'N': str(data['performance_metrics']['ram_mem']['used_mem'])},
                'percentage_used': {'N': str(data['performance_metrics']['ram_mem']['percentage_used'])},
              }
            },
            'disc_storage': {
              'M': {
                'total_storage': {'N': str(data['performance_metrics']['disc_storage']['total_storage'])},
                'used_storage': {'N': str(data['performance_metrics']['disc_storage']['used_storage'])},
                'available_storage': {'N': str(data['performance_metrics']['disc_storage']['available_storage'])},
                'percentage_used': {'N': str(data['performance_metrics']['disc_storage']['percentage_used'])},
              }
            }
          }
        },
        'overall_performance_%"': {'N': str(data['overall_performance_%'])},
        'created_at': {'S': data['timestamp']},
        'expiration_timestamp': {'N': str(setRecordExpirationDate(30))}
      }

      response = client.put_item(
        TableName='edgeNodeMetrics',
        Item = dynamoJson,
        ReturnValues='NONE',
      )

      return jsonify({"status": "success", "dtat": response})
    else:
      return jsonify({"error": "No data provided"}), 400
  
  except ParamValidationError as e:
    print("Parameter validation error:", e)
    return jsonify({"error": "Parameter validation error", "details": str(e)}), 400
  except Exception as e:
    print("General error:", e)
    return jsonify({"error": "An error occurred", "details": str(e)}), 500


def get_metrics(start_date, end_date, limit, type):

    if not start_date or not end_date or not type:
      return jsonify({"error": "type, start_date and end_date are required"}), 400

    start_timestamp = f"{start_date} 00:00:00"
    end_timestamp = f"{end_date} 23:59:59"

    if type == 'sensor':
      metric_table_name = 'sensorMetrics'
    elif type == 'node':
      metric_table_name = 'edgeNodeMetrics'
    else:
      return jsonify({"error": "type can only take the value of 'node' or 'sensor'"}), 400
       
    try:
      response = client.scan(
        TableName=metric_table_name,
        FilterExpression="created_at BETWEEN :start AND :end",
        ExpressionAttributeValues={
          ':start': {'S': start_timestamp},
          ':end': {'S': end_timestamp}
        },
        Limit=limit
      )
        
      items = response.get('Items', [])
      metrics = deserialize_dynamo_object(items)
      updated_metrics = update_entity_details(type, metrics)
      
      return jsonify({
        "metrics": updated_metrics,
        "count": len(metrics)
      }), 200
    
    except client.exceptions.ClientError as e:
        return jsonify({"error": e.response['Error']['Message']}), 500


def add_sensor_metric(data):
  try:
    if data:
      payload = {
        'metric_id': {'S': f'{(random_string_generator(30))}'.upper()},
        'sensor_id': {'S': data['sensorId']},
        'geoLocation': {
          'M': {
            'lat': {'N': str(data['geoLocation']['lat'])},
            'long': {'N': str(data['geoLocation']['long'])}
          }
        },
        'accessPoints': {
          'L': [
            {'M': {'ssid': {'S': ap['ssid']}, 'rssi': {'N': str(ap['rssi'])} }} for ap in data['accessPoints']
          ]
        },
        'created_at': {'S': data['timestamp']},
        'expiration_timestamp': {'N': str(setRecordExpirationDate(30))}
      }

      response = client.put_item(
        TableName='sensorMetrics',
        Item = payload,
        ReturnValues='NONE',
      )

      return jsonify({"status": "success", "dtat": response})
    else:
      return jsonify({"error": "No data provided"}), 400
  except ParamValidationError as e:
    print("Parameter validation error:", e)
    return jsonify({"error": "Parameter validation error", "details": str(e)}), 400
  except Exception as e:
    print("General error:", e)
    return jsonify({"error": "An error occurred", "details": str(e)}), 500
 

def get_last_edgenode_metric_records():
  partition_keys = get_partition_keys()
  last_records = []
  for partition_key_value in partition_keys:
    try:
      response = client.query(
        TableName = 'edgeNodeMetrics',
        KeyConditionExpression=f"edge_node_id = :partition_key",
        ExpressionAttributeValues={ ":partition_key": { "S": partition_key_value } },
        ScanIndexForward = False,  # Sorted descending order by timestamp
        Limit = 1 
      )
      if 'Items' in response and response['Items']:
        items = deserialize_dynamo_object(response['Items'])
        updated_metrics = update_entity_details('node', items)
        last_records.append(updated_metrics[0])
      
    except Exception as e:
      print(f"Error fetching last record for {partition_key_value}: {e}")

  return last_records


def sensor_connection_status(data):
  try:
    if data:
      payload = {
        'sensor_id': {'S': data['sensor_id']},
        'edge_node_ssid': {'S': data['edge_node_ssid']},
        'action': {'S': data['action']},
        'date_time': {'S': data['date_time']},
        'expiration_timestamp': {'N': str(setRecordExpirationDate(30))}
      }

      response = client.put_item(
        TableName='sensorConnectionStatusLog',
        Item = payload,
        ReturnValues='NONE',
      )

      return jsonify({"status": "success", "dtat": response})
    else:
      return jsonify({"error": "No data provided"}), 400
  except ParamValidationError as e:
    print("Parameter validation error:", e)
    return jsonify({"error": "Parameter validation error", "details": str(e)}), 400
  except Exception as e:
    print("General error:", e)
    return jsonify({"error": "An error occurred", "details": str(e)}), 500


def edge_node_status_log(data):
  try:
    if not data:
      return jsonify({'error': "Please provide the edge node ssid"}), 400

    table_name = 'edgeNodeStatusLog'
    resp = client.scan(
      TableName=table_name,
      FilterExpression="edge_node_ssid = :edge_node_ssid",
      ExpressionAttributeValues={":edge_node_ssid": {'S': data['edgeNodeSsid']}}
    )
    resp_items = resp.get('Items', [])
    serialized_items = deserialize_dynamo_object(resp_items) if len(resp_items) > 0 else []
    if not serialized_items:
      print(f"No existing record found for {data['edgeNodeSsid']}, creating a new one.")
      serialized_items = [{}]  # Placeholder for new record
      
    modifiedAt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    dynamoJson = {
      'edge_node_ssid': {'S': data['edgeNodeSsid']},
      'date_modified': {'S': modifiedAt},
    }

    # build up dynamo Object list of strings
    if data['containers']:
      # if len(data['containers'])
      combined_containers = list(set(serialized_items[0].get('containers', []) + data.get('containers', [])))
      container_list = [{'S': c} for c in combined_containers]
      dynamoJson['containers'] = {'L': container_list}
    else:
      container_list = [{'S': c} for c in serialized_items[0].get('containers', [])]
      dynamoJson['containers'] = {'L': container_list}

    if data['sensors']:
      combined_sensors = list(set(serialized_items[0].get('sensors', []) + data.get('sensors', [])))
      sensor_list = [{'S': c} for c in combined_sensors]
      dynamoJson['sensors'] = {'L': sensor_list}
    else:
      sensor_list = [{'S': c} for c in serialized_items[0].get('sensors', [])]
      dynamoJson['sensors'] = {'L': sensor_list}

    response = client.put_item(
      TableName=table_name,
      Item=dynamoJson
    )

    return jsonify({'message': "Edge node record updated successfully", 'response': response}), 201
  except ParamValidationError as e:
    print("Parameter validation error:", e)
    return jsonify({"error": "Parameter validation error", "details": str(e)}), 400
  except Exception as e:
    print("General error:", e)
    return jsonify({"error": "An error occurred", "details": str(e)}), 500


def delete_item_from_edge_node(data):
  try:
      if not data:
        return jsonify({'error': "Please provide the edge node ssid and item details"}), 400

      table_name = 'edgeNodeStatusLog'
      edge_node_ssid = data.get('edgeNodeSsid')
      item_to_delete = data.get('item')
      item_type = data.get('itemType')  # Can be 'sensor' or 'container'

      if not edge_node_ssid or not item_to_delete or not item_type:
        return jsonify({'error': "Missing required fields: edgeNodeSsid, item, or itemType"}), 400

      resp = client.scan(
        TableName=table_name,
        FilterExpression="edge_node_ssid = :edge_node_ssid",
        ExpressionAttributeValues={":edge_node_ssid": {'S': edge_node_ssid}}
      )

      resp_items = resp.get('Items', [])
      if not resp_items:
        return jsonify({'error': "Edge node record not found"}), 404

      serialized_items = deserialize_dynamo_object(resp_items)
      record = serialized_items[0]

      if item_type == 'sensor':
          if item_to_delete in record.get('sensors', []):
              record['sensors'].remove(item_to_delete)
          else:
              return jsonify({'error': f"Sensor {item_to_delete} not found"}), 404
      elif item_type == 'container':
          if item_to_delete in record.get('containers', []):
              record['containers'].remove(item_to_delete)
          else:
              return jsonify({'error': f"Container {item_to_delete} not found"}), 404
      else:
          return jsonify({'error': "Invalid item type. Use 'sensor' or 'container'."}), 400

      modifiedAt = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
      dynamoJson = {
        'edge_node_ssid': {'S': edge_node_ssid},
        'date_modified': {'S': modifiedAt},
        'containers': {'L': [{'S': c} for c in record.get('containers', [])]},
        'sensors': {'L': [{'S': c} for c in record.get('sensors', [])]}
      }

      response = client.put_item(
        TableName=table_name,
        Item=dynamoJson
      )

      return jsonify({'message': "Edge node record updated successfully", 'response': response}), 200

  except ParamValidationError as e:
      print("Parameter validation error:", e)
      return jsonify({"error": "Parameter validation error", "details": str(e)}), 400
  except Exception as e:
      print("General error:", e)
      return jsonify({"error": "An error occurred", "details": str(e)}), 500


def get_edge_node_status_log():
  try: 
    resp = client.scan(
      TableName='edgeNodeStatusLog',
    )
    node_items = resp.get('Items', [])
    return deserialize_dynamo_object(node_items)
  except Exception as e:
    print("General error:", e)
    return jsonify({"error": "An error occurred", "details": str(e)}), 500

