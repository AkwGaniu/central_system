from flask import jsonify
import boto3

from ..util import haversine
from .data_controller import get_last_edgenode_metric_records
client = boto3.client('dynamodb')

def get_best_node(sensor_data):
    edge_nodes_data = get_last_edgenode_metric_records()
    core_location = sensor_data['geoLocation']
    access_points = sensor_data['accessPoints']

    weights = {'rssi': 0.5, 'distance': 0.3, 'memory': 0.15, 'storage': 0.05}

    # Prepare edge nodes with relevant data
    edge_nodes = []
    for edge_node_data in edge_nodes_data:
        edge_node = edge_node_data['edge_node']
        metrics = edge_node_data['performance_metrics']
        node = {
          "edge_node_id": edge_node['edge_node_id'],
          "edge_node_name": edge_node['edge_node_name'],
          "ssid": edge_node['wap_ssid'],
          "ip_address": edge_node['ip_address'],
          "lat": float(edge_node['location_latitude']),
          "long": float(edge_node['location_longitude']),
          "rssi": None,
          "available_storage": int(metrics['disc_storage']['available_storage']),
          "available_mem": int(metrics['ram_mem']['available_mem']),
        }
        edge_nodes.append(node)
    
    # Match RSSI values to the edge nodes
    for ap in access_points:
        for node in edge_nodes:
            if ap['ssid'] == node['ssid']:
                node['rssi'] = abs(int(ap['rssi']))  # Convert RSSI to positive for normalization
    
    # Filter out nodes without RSSI data
    edge_nodes = [node for node in edge_nodes if node['rssi'] is not None]
    if not edge_nodes:
      return None
    
    # Normalize metrics
    min_rssi = min([node['rssi'] for node in edge_nodes])
    max_rssi = max([node['rssi'] for node in edge_nodes])
    min_distance = float('inf')
    max_distance = float('-inf')
    min_storage = min([node['available_storage'] for node in edge_nodes])
    max_storage = max([node['available_storage'] for node in edge_nodes])
    min_mem = min([node['available_mem'] for node in edge_nodes])
    max_mem = max([node['available_mem'] for node in edge_nodes])

    
    # Calculate distances and update min/max for distances
    for node in edge_nodes:
        distance = haversine(
            core_location['lat'], core_location['long'],
            node['lat'], node['long']
        )
        node['distance'] = distance
        min_distance = min(min_distance, distance)
        max_distance = max(max_distance, distance)
    
    highest_score = float('-inf')
    best_node = None
    for node in edge_nodes:
      '''
        Instead of normalizing rssi directly, I invert the RSSI values by taking
        the absolute difference from the maximumpossible RSSI value (strongest signal).
        This ensures that stronger signals (closer to 0) yield higher normalized values.
      '''
      normalized_rssi = (max_rssi - node['rssi']) / (max_rssi - min_rssi) if max_rssi != min_rssi else 1
      normalized_distance = (node['distance'] - min_distance) / (max_distance - min_distance) if max_distance != min_distance else 1
      normalized_storage = (node['available_storage'] - min_storage) / (max_storage - min_storage) if max_storage != min_storage else 1
      normalized_mem = (node['available_mem'] - min_mem) / (max_mem - min_mem) if max_mem != min_mem else 1
      
      score = (
          (weights['rssi'] * normalized_rssi) +
          (weights['distance'] * (1 - normalized_distance)) +  # Closer distance is better
          (weights['storage'] * normalized_storage) +
          (weights['memory'] * normalized_mem)
      )
      
      if score > highest_score:
        highest_score = score
        best_node = {
          "edge_node_id": node['edge_node_id'],
          "edge_node_name": node['edge_node_name'],
          "ssid": node['ssid'],
          "ip_address": node['ip_address']
          }
    
    return jsonify(best_node), 200
