from flask import Blueprint, request
from ..controller.entity_controller import create_edge_node, create_sensor

entity_bp = Blueprint('entity', __name__)

@entity_bp.route('/entity/sensor', methods = ['POST'])
def create_sensor_handler():
  data = request.get_json()
  return create_sensor(data)


@entity_bp.route('/entity/edge_node', methods = ['POST'])
def create_edge_node_handler():
  data = request.get_json()
  return create_edge_node(data)

