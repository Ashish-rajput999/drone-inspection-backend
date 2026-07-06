import json
import uuid
from typing import Dict, Any
from src.common.db import put_item
from src.common.responses import success_response, error_response

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    POST /warehouses
    Creates a new warehouse.
    Access pattern: PK=WAREHOUSE#<id>, SK=METADATA
    """
    try:
        body = json.loads(event.get('body', '{}'))
        name = body.get('name')
        location = body.get('location')

        if not name:
            return error_response("Missing required field 'name'", 400)

        warehouse_id = str(uuid.uuid4())
        
        item = {
            'PK': f'WAREHOUSE#{warehouse_id}',
            'SK': 'METADATA',
            'warehouseId': warehouse_id,
            'name': name,
            'location': location
        }
        
        put_item(item)
        
        return success_response({
            "message": "Warehouse created successfully",
            "warehouseId": warehouse_id,
            "warehouse": item
        }, 201)

    except json.JSONDecodeError:
        return error_response("Invalid JSON in request body", 400)
    except Exception as e:
        print(f"Error creating warehouse: {e}")
        return error_response("Internal Server Error", 500)
