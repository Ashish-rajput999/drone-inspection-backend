from typing import Dict, Any
from src.common.db import query_images_by_inspection
from src.common.responses import success_response, error_response

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    GET /inspections/{inspection_id}/images
    Lists images for an inspection.
    Access pattern: Query base table, PK=INSPECTION#<id>, SK begins_with IMAGE#
    """
    try:
        path_parameters = event.get('pathParameters', {}) or {}
        inspection_id = path_parameters.get('inspection_id')
        
        if not inspection_id:
            return error_response("Missing inspection_id in path", 400)

        items = query_images_by_inspection(inspection_id)
        
        return success_response({
            "inspectionId": inspection_id,
            "images": items
        })

    except Exception as e:
        print(f"Error listing images by inspection: {e}")
        return error_response("Internal Server Error", 500)
