from flask import Blueprint, request
from ..controller.sensor_controller import add_container, get_containers

sensor_bp = Blueprint('sensor', __name__)

@sensor_bp.route('/sensor/container', methods = ['POST'])
def add_container_handler():
  data = request.get_json()
  return add_container(data)


@sensor_bp.route('/sensor/container', methods = ['GET'])
def get_containers_handler():
  mac_addresses = str(request.args.get("mac_addrs")).split(',')
  sensor_id = request.args.get('sensor_id')
  return get_containers(mac_addresses, sensor_id)
