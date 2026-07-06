import json
import logging
from typing import Any, Dict

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def _build_response(status_code: int, body: Dict[str, Any]) -> Dict[str, Any]:
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json",
            "Access-Control-Allow-Origin": "*",
            "Access-Control-Allow-Methods": "GET,POST,OPTIONS",
            "Access-Control-Allow-Headers": "Content-Type,X-Amz-Date,Authorization,X-Api-Key,X-Amz-Security-Token"
        },
        "body": json.dumps(body)
    }

def success_response(data: Dict[str, Any], status_code: int = 200) -> Dict[str, Any]:
    """Return a successful HTTP response."""
    return _build_response(status_code, data)

def error_response(message: str, status_code: int = 400) -> Dict[str, Any]:
    """Return an error HTTP response."""
    if status_code >= 500:
        logger.error(f"Internal Server Error: {message}")
    else:
        logger.warning(f"Client Error ({status_code}): {message}")
        
    return _build_response(status_code, {"error": message})
