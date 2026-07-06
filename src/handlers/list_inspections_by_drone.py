from typing import Dict, Any
from src.common.db import query_inspections_by_drone
from src.common.responses import success_response, error_response

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    GET /drones/{drone_id}/inspections
    Lists inspections by drone.
    Access pattern: Query GSI1, GSI1PK=DRONE#<id>, GSI1SK begins_with INSPECTION#
    """
    try:
        path_parameters = event.get('pathParameters', {}) or {}
        drone_id = path_parameters.get('drone_id')
        
        if not drone_id:
            return error_response("Missing drone_id in path", 400)

        items = query_inspections_by_drone(drone_id)
        
        return success_response({
            "droneId": drone_id,
            "inspections": items
        })

    except Exception as e:
        print(f"Error listing inspections by drone: {e}")
        return error_response("Internal Server Error", 500)
