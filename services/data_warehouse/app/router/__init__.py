from .data_routes import metric_bp
from .entity_routes import entity_bp
from .compute_routes import compute_bp
from .sensor_routes import sensor_bp

blueprints = [metric_bp, entity_bp, compute_bp, sensor_bp]

def register_blueprints(app):
    for bp in blueprints:
        app.register_blueprint(bp)
