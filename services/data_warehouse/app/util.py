import random
import string
import boto3
from boto3.dynamodb.types import TypeDeserializer
import math
from datetime import datetime, timedelta

client = boto3.client('dynamodb')

def random_string_generator(str_size):
  chars = string.ascii_letters
  return ''.join(random.choice(chars) for x in range(str_size))


def deserialize_dynamo_object(items):
  deserializer = TypeDeserializer()
  return [{key: deserializer.deserialize(value) for key, value in item.items()} for item in items]


def update_entity_details(type, metrics):
  if type == 'sensor':
    entity_table_name = 'sensors'
  elif type == 'node':
    entity_table_name = 'edgeNodes'
  
  entity_resp = client.scan(
    TableName=entity_table_name,
  )
  entity_items = entity_resp.get('Items', [])
  entities = deserialize_dynamo_object(entity_items)

  updated_metrics = []
  for metric in metrics:
    for entity in entities:
      if type == 'sensor':
        if entity['sensor_id'] == metric['sensor_id']:
          metric['sensor'] = entity
          updated_metrics.append(metric)
      elif type == 'node':
        if entity['edge_node_id'] == metric['edge_node_id']:
          metric['edge_node'] = entity
          updated_metrics.append(metric)
  
  return updated_metrics


# Haversine formula to calculate distance between two points
def haversine(lat1, lon1, lat2, lon2):
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
    c = 2 * math.asin(math.sqrt(a))
    r = 6371  # Radius of Earth in kilometers
    return c * r  # Distance in kilometers


def get_partition_keys():
  edge_nodes_resp = client.scan(
    TableName='edgeNodes',
  )
  node_items = edge_nodes_resp.get('Items', [])
  return [node['edge_node_id'] for node in deserialize_dynamo_object(node_items)]


def setRecordExpirationDate(days):
  currentdate = datetime.now() + timedelta(days=days)
  return int(currentdate.timestamp())