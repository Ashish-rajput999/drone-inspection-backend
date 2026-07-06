from typing import Dict, Any
from src.common.db import query_inspections_by_warehouse
from src.common.responses import success_response, error_response

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    GET /warehouses/{warehouse_id}/inspections
    Lists inspections by warehouse.
    Access pattern: Query base table, PK=WAREHOUSE#<id>, SK begins_with INSPECTION#
    """
    try:
        path_parameters = event.get('pathParameters', {}) or {}
        warehouse_id = path_parameters.get('warehouse_id')
        
        if not warehouse_id:
            return error_response("Missing warehouse_id in path", 400)

        items = query_inspections_by_warehouse(warehouse_id)
        
        return success_response({
            "warehouseId": warehouse_id,
            "inspections": items
        })

    except Exception as e:
        print(f"Error listing inspections by warehouse: {e}")
        return error_response("Internal Server Error", 500)
