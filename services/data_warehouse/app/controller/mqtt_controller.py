import paho.mqtt.client as mqtt
from flask_socketio import SocketIO

socketio = SocketIO(cors_allowed_origins="*")

# MQTT Configuration
MQTT_BROKER = "a3n8xluggh7z2x-ats.iot.eu-west-2.amazonaws.com"
MQTT_PORT = 8883
MQTT_TOPIC = "logs"

# DEV
CA_CERT = "client_cred/AmazonRootCA1.pem"
CERTFILE = "client_cred/0b62a9cf083cd821bb8c5cf5deb93aa3e0dbb7c9b6974fbef6abca86b25e7e95-certificate.pem.crt"
KEYFILE = "client_cred/0b62a9cf083cd821bb8c5cf5deb93aa3e0dbb7c9b6974fbef6abca86b25e7e95-private.pem.key"

# LIVE
# CA_CERT = "/app/client_cred/AmazonRootCA1.pem"
# CERTFILE = "/app/client_cred/0b62a9cf083cd821bb8c5cf5deb93aa3e0dbb7c9b6974fbef6abca86b25e7e95-certificate.pem.crt"
# KEYFILE = "/app/client_cred/0b62a9cf083cd821bb8c5cf5deb93aa3e0dbb7c9b6974fbef6abca86b25e7e95-private.pem.key"

# Initialize MQTT Client
mqtt_client = mqtt.Client()

# Enable TLS for secure connection
mqtt_client.tls_set(ca_certs=CA_CERT, certfile=CERTFILE, keyfile=KEYFILE)

# MQTT Connection Event 
def on_connect(client, userdata, flags, rc):
    if rc == 0:
        print("✅ MQTT Connected Successfully")
        client.subscribe([(MQTT_TOPIC, 0)])
    else:
        print(f"❌ MQTT Connection Failed with Code {rc}")

# MQTT Message Event
def on_message(client, userdata, msg):
    data = msg.payload.decode('utf-8')

    # Emit event to frontend via WebSocket
    socketio.emit('log_update', data)

# Assign MQTT event handlers
mqtt_client.on_connect = on_connect
mqtt_client.on_message = on_message

# Connect to MQTT Broker
mqtt_client.connect(host=MQTT_BROKER, port=MQTT_PORT, keepalive=60)

# Start MQTT Loop in the Background
mqtt_client.loop_start()
