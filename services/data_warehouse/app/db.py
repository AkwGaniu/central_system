import boto3

client = boto3.client('dynamodb')

def create_tables():
    try:
        # client.delete_table(TableName='edgeNodeMetrics')
        # client.delete_table(TableName='edge_nodeMetrics')

        edgeMetricsTable = 'edgeNodeMetrics'
        sensorMetricsTable = 'sensorMetrics'
        sensor = 'sensors'
        edgeNode = 'edgeNodes'
        sensorConnectionStatusLog = 'sensorConnectionStatusLog'
        sensorContainers = 'sensorContainers'
        edgeNodeStatusLog = 'edgeNodeStatusLog'

        response = client.list_tables()

        if edgeMetricsTable not in response['TableNames']:
            client.create_table(
                TableName=edgeMetricsTable,
                KeySchema=[
                    {"AttributeName": "edge_node_id", "KeyType": "HASH"},
                    {"AttributeName": "created_at", "KeyType": "RANGE"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "edge_node_id", "AttributeType": "S"},
                    {"AttributeName": "created_at", "AttributeType": "S"}
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {edgeMetricsTable} created successfully.")
        else:
            print(f"Table {edgeMetricsTable} already exist")
        
        if sensorMetricsTable not in response['TableNames']:
            client.create_table(
                TableName=sensorMetricsTable,
                KeySchema=[
                    {"AttributeName": "sensor_id", "KeyType": "HASH"},
                    {"AttributeName": "created_at", "KeyType": "RANGE"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "sensor_id", "AttributeType": "S"},
                    {"AttributeName": "created_at", "AttributeType": "S"}
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {sensorMetricsTable} created successfully.")
        else:
            print(f"Table {sensorMetricsTable} already exist")
        
        if sensor not in response['TableNames']:
            client.create_table(
                TableName=sensor,
                KeySchema=[
                    {"AttributeName": "sensor_id", "KeyType": "HASH"},
                    {"AttributeName": "sensor_name", "KeyType": "RANGE"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "sensor_id", "AttributeType": "S"},
                    {"AttributeName": "sensor_name", "AttributeType": "S"},
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'sensor_name-index',
                        'KeySchema': [
                            {'AttributeName': 'sensor_name', 'KeyType': 'HASH'}
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        },
                        'ProvisionedThroughput': {
                            'ReadCapacityUnits': 5,
                            'WriteCapacityUnits': 5
                        }
                    }
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {sensor} created successfully.")
        else:
            print(f"Table {sensor} already exist")
        
        if edgeNode not in response['TableNames']:
            client.create_table(
                TableName=edgeNode,
                KeySchema=[
                    {"AttributeName": "edge_node_id", "KeyType": "HASH"},
                    {"AttributeName": "edge_node_name", "KeyType": "RANGE"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "edge_node_id", "AttributeType": "S"},
                    {"AttributeName": "edge_node_name", "AttributeType": "S"},
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'edge_node_name-index',
                        'KeySchema': [
                            {'AttributeName': 'edge_node_name', 'KeyType': 'HASH'}
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        },
                        'ProvisionedThroughput': {
                            'ReadCapacityUnits': 5,
                            'WriteCapacityUnits': 5
                        }
                    }
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {edgeNode} created successfully.")
        else:
            print(f"Table {edgeNode} already exist")
        
        if sensorConnectionStatusLog not in response['TableNames']:
            client.create_table(
                TableName=sensorConnectionStatusLog,
                KeySchema=[
                    {"AttributeName": "sensor_id", "KeyType": "HASH"},
                    {"AttributeName": "date_time", "KeyType": "RANGE"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "sensor_id", "AttributeType": "S"},
                    {"AttributeName": "date_time", "AttributeType": "S"},
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {sensorConnectionStatusLog} created successfully.")
        else:
            print(f"Table {sensorConnectionStatusLog} already exist")
        
        if sensorContainers not in response['TableNames']:
            client.create_table(
                TableName=sensorContainers,
                KeySchema=[
                    {"AttributeName": "mac_address", "KeyType": "HASH"},
                    {"AttributeName": "sensor_id", "KeyType": "RANGE"}
                ],
                AttributeDefinitions=[
                    {"AttributeName": "mac_address", "AttributeType": "S"},
                    {"AttributeName": "sensor_id", "AttributeType": "S"},
                ],
                GlobalSecondaryIndexes=[
                    {
                        'IndexName': 'sensor_id-index',
                        'KeySchema': [
                            {'AttributeName': 'sensor_id', 'KeyType': 'HASH'}
                        ],
                        'Projection': {
                            'ProjectionType': 'ALL'
                        },
                        'ProvisionedThroughput': {
                            'ReadCapacityUnits': 5,
                            'WriteCapacityUnits': 5
                        }
                    }
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {sensorContainers} created successfully.")
        else:
            print(f"Table {sensorContainers} already exist")
        
        if edgeNodeStatusLog not in response['TableNames']:
            client.create_table(
                TableName=edgeNodeStatusLog,
                KeySchema=[
                    {"AttributeName": "edge_node_ssid", "KeyType": "HASH"},
                ],
                AttributeDefinitions=[
                    {"AttributeName": "edge_node_ssid", "AttributeType": "S"},
                ],
                ProvisionedThroughput={
                    "ReadCapacityUnits": 5,
                    "WriteCapacityUnits": 5
                }
            )
            print(f"Table {edgeNodeStatusLog} created successfully.")
        else:
            print(f"Table {edgeNodeStatusLog} already exist")
        
    except Exception as e:
        print(e)


if __name__ == "__main__":
    create_tables()
