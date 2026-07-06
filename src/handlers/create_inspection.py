import json
import uuid
import datetime
from typing import Dict, Any
from src.common.db import put_item, get_warehouse, get_drone
from src.common.responses import success_response, error_response

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    POST /inspections
    Creates an inspection for a warehouse & drone.
    Access pattern: PK=WAREHOUSE#<wh_id>, SK=INSPECTION#<id>, GSI1PK=DRONE#<drone_id>, GSI1SK=INSPECTION#<id>
    """
    try:
        body = json.loads(event.get('body', '{}'))
        warehouse_id = body.get('warehouseId')
        drone_id = body.get('droneId')
        details = body.get('details', '')

        if not warehouse_id or not drone_id:
            return error_response("Missing warehouseId or droneId in request body", 400)

        # Validate warehouse exists
        warehouse = get_warehouse(warehouse_id)
        if not warehouse:
            return error_response(f"Warehouse {warehouse_id} not found", 404)

        # Validate drone belongs to warehouse
        drone = get_drone(warehouse_id, drone_id)
        if not drone:
            return error_response(f"Drone {drone_id} not found in Warehouse {warehouse_id}", 404)

        inspection_id = str(uuid.uuid4())
        timestamp = datetime.datetime.utcnow().isoformat()
        
        item = {
            'PK': f'WAREHOUSE#{warehouse_id}',
            'SK': f'INSPECTION#{inspection_id}',
            'GSI1PK': f'DRONE#{drone_id}',
            'GSI1SK': f'INSPECTION#{inspection_id}',
            'inspectionId': inspection_id,
            'warehouseId': warehouse_id,
            'droneId': drone_id,
            'details': details,
            'createdAt': timestamp
        }
        
        put_item(item)
        
        return success_response({
            "message": "Inspection created successfully",
            "inspectionId": inspection_id,
            "inspection": item
        }, 201)

    except json.JSONDecodeError:
        return error_response("Invalid JSON in request body", 400)
    except Exception as e:
        print(f"Error creating inspection: {e}")
        return error_response("Internal Server Error", 500)
