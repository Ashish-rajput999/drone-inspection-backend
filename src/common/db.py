import os
import boto3
from boto3.dynamodb.conditions import Key
from botocore.exceptions import ClientError

# Initialize DynamoDB resource
# Using boto3.resource allows for higher-level table operations
dynamodb = boto3.resource('dynamodb')

# Table name is passed via environment variable from SAM template
table_name = os.environ.get('TABLE_NAME', 'DroneInspectionTable')
table = dynamodb.Table(table_name)

def get_warehouse(warehouse_id: str):
    """Fetch a warehouse by ID."""
    try:
        response = table.get_item(
            Key={
                'PK': f'WAREHOUSE#{warehouse_id}',
                'SK': 'METADATA'
            }
        )
        return response.get('Item')
    except ClientError as e:
        print(f"Error getting warehouse: {e}")
        raise

def get_drone(warehouse_id: str, drone_id: str):
    """Fetch a drone belonging to a specific warehouse."""
    try:
        response = table.get_item(
            Key={
                'PK': f'WAREHOUSE#{warehouse_id}',
                'SK': f'DRONE#{drone_id}'
            }
        )
        return response.get('Item')
    except ClientError as e:
        print(f"Error getting drone: {e}")
        raise

def put_item(item: dict):
    """Put an item into the DynamoDB table."""
    try:
        table.put_item(Item=item)
    except ClientError as e:
        print(f"Error putting item: {e}")
        raise

def query_inspections_by_warehouse(warehouse_id: str):
    """Query inspections for a warehouse from the base table."""
    try:
        response = table.query(
            KeyConditionExpression=Key('PK').eq(f'WAREHOUSE#{warehouse_id}') & Key('SK').begins_with('INSPECTION#')
        )
        return response.get('Items', [])
    except ClientError as e:
        print(f"Error querying inspections by warehouse: {e}")
        raise

def query_inspections_by_drone(drone_id: str):
    """Query inspections for a drone using GSI1."""
    try:
        response = table.query(
            IndexName='GSI1',
            KeyConditionExpression=Key('GSI1PK').eq(f'DRONE#{drone_id}') & Key('GSI1SK').begins_with('INSPECTION#')
        )
        return response.get('Items', [])
    except ClientError as e:
        print(f"Error querying inspections by drone: {e}")
        raise

def query_images_by_inspection(inspection_id: str):
    """Query images for an inspection from the base table."""
    try:
        response = table.query(
            KeyConditionExpression=Key('PK').eq(f'INSPECTION#{inspection_id}') & Key('SK').begins_with('IMAGE#')
        )
        return response.get('Items', [])
    except ClientError as e:
        print(f"Error querying images by inspection: {e}")
        raise
