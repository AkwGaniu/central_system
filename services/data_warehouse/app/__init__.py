import os
from flask import Flask, render_template
from .router import register_blueprints
from .controller.mqtt_controller import socketio
# from .controller.mqtt_controller import mqtt_client, socketio  # Import MQTT & WebSocket
from flask_cors import CORS

def create_app():
    app = Flask(__name__, instance_relative_config=True)
    
    CORS(app)  # Eables CORS for all routes

    # Initialize Flask-SocketIO
    socketio.init_app(app)

    # Ensure instance folder exists
    try:
        os.makedirs(app.instance_path)
    except OSError:
        pass

    # Register blueprints
    register_blueprints(app)

    @app.route('/', methods=['GET'])
    def index():
        return render_template('dashboard.html')

    return app
