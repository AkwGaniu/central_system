from flask import Blueprint, request
from ..controller.data_controller import add_edge_node_metric, add_sensor_metric, get_metrics, sensor_connection_status, edge_node_status_log, get_edge_node_status_log, delete_item_from_edge_node

# Define a Blueprint
metric_bp = Blueprint('metric', __name__)

# Routes definitions
@metric_bp.route('/metric/edge', methods=['POST'])
def add_edge_node_metric_handler():
  data = request.get_json()
  return add_edge_node_metric(data)


@metric_bp.route('/metric/sensor', methods=['POST'])
def sensor_metric_handler():
  data = request.get_json()
  return add_sensor_metric(data)


@metric_bp.route('/metric/sensor/status', methods=['POST'])
def sensor_connection_status_handler():
  data = request.get_json()
  return sensor_connection_status(data)


@metric_bp.route('/metric/edge/log', methods=['POST'])
def edge_node_status_log_handler():
  data = request.get_json()
  return edge_node_status_log(data)


@metric_bp.route('/metric/edge/log', methods=['GET'])
def get_edge_node_status_log_handler():
  return get_edge_node_status_log()


@metric_bp.route('/metric/edge/log', methods=['DELETE'])
def delete_item_from_edge_node_handler():
  data = request.get_json()
  return delete_item_from_edge_node(data)


@metric_bp.route('/metric/', methods=['GET'])
def get_edge_node_metrics_handler():
  start_date = request.args.get("start_date")  # Expected in format 'YYYY-MM-DD'
  end_date = request.args.get("end_date")  # Expected in format 'YYYY-MM-DD'
  limit = int(request.args.get("limit", 50))  # Limit to 50 by default
  type = request.args.get("type")
  return get_metrics(start_date=start_date, end_date=end_date, limit=limit, type=type)


