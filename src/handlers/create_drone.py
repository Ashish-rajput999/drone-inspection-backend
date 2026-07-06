import json
import uuid
from typing import Dict, Any
from src.common.db import put_item, get_warehouse
from src.common.responses import success_response, error_response

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    POST /warehouses/{warehouse_id}/drones
    Creates a new drone for a warehouse.
    Access pattern: PK=WAREHOUSE#<wh_id>, SK=DRONE#<id>, GSI1PK=DRONE#<id>, GSI1SK=METADATA
    """
    try:
        path_parameters = event.get('pathParameters', {}) or {}
        warehouse_id = path_parameters.get('warehouse_id')
        
        if not warehouse_id:
            return error_response("Missing warehouse_id in path", 400)

        # Validate warehouse exists
        warehouse = get_warehouse(warehouse_id)
        if not warehouse:
            return error_response(f"Warehouse {warehouse_id} not found", 404)

        body = json.loads(event.get('body', '{}'))
        model = body.get('model')

        if not model:
            return error_response("Missing required field 'model'", 400)

        drone_id = str(uuid.uuid4())
        
        item = {
            'PK': f'WAREHOUSE#{warehouse_id}',
            'SK': f'DRONE#{drone_id}',
            'GSI1PK': f'DRONE#{drone_id}',
            'GSI1SK': 'METADATA',
            'warehouseId': warehouse_id,
            'droneId': drone_id,
            'model': model
        }
        
        put_item(item)
        
        return success_response({
            "message": "Drone created successfully",
            "droneId": drone_id,
            "drone": item
        }, 201)

    except json.JSONDecodeError:
        return error_response("Invalid JSON in request body", 400)
    except Exception as e:
        print(f"Error creating drone: {e}")
        return error_response("Internal Server Error", 500)
