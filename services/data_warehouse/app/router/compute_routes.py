from flask import Blueprint, request
from ..controller.compute_controller import get_best_node

compute_bp = Blueprint('compute', __name__)

@compute_bp.route('/compute/best_node', methods=['POST'])
def get_last_edgenode_metric_records_handler():
  data = request.get_json()
  return get_best_node(data)