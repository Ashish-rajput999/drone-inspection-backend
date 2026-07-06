import os
import uuid
import datetime
import boto3
from typing import Dict, Any
from src.common.db import put_item
from src.common.responses import success_response, error_response

s3_client = boto3.client('s3', config=boto3.session.Config(signature_version='s3v4'))
bucket_name = os.environ.get('BUCKET_NAME')

def lambda_handler(event: Dict[str, Any], context: Any) -> Dict[str, Any]:
    """
    POST /inspections/{inspection_id}/images/upload-url
    Generate an S3 pre-signed PUT URL for uploading an inspection image.
    Writes an IMAGE metadata item to DynamoDB with status PENDING_UPLOAD.
    Access pattern: PK=INSPECTION#<id>, SK=IMAGE#<image_id>
    """
    try:
        path_parameters = event.get('pathParameters', {}) or {}
        inspection_id = path_parameters.get('inspection_id')
        
        if not inspection_id:
            return error_response("Missing inspection_id in path", 400)

        if not bucket_name:
            print("BUCKET_NAME environment variable is not set")
            return error_response("Internal Server Error", 500)

        # Generate a unique image ID and object key
        image_id = str(uuid.uuid4())
        object_key = f"inspections/{inspection_id}/{image_id}.jpg"
        
        # Generate presigned URL (valid for 5 minutes)
        try:
            presigned_url = s3_client.generate_presigned_url(
                'put_object',
                Params={
                    'Bucket': bucket_name,
                    'Key': object_key,
                    'ContentType': 'image/jpeg'
                },
                ExpiresIn=300
            )
        except Exception as e:
            print(f"Error generating presigned URL: {e}")
            return error_response("Failed to generate upload URL", 500)

        # Write IMAGE item to DynamoDB
        timestamp = datetime.datetime.utcnow().isoformat()
        item = {
            'PK': f'INSPECTION#{inspection_id}',
            'SK': f'IMAGE#{image_id}',
            'imageId': image_id,
            'inspectionId': inspection_id,
            'objectKey': object_key,
            'status': 'PENDING_UPLOAD',
            'createdAt': timestamp
        }
        
        put_item(item)
        
        return success_response({
            "uploadUrl": presigned_url,
            "imageId": image_id,
            "image": item
        })

    except Exception as e:
        print(f"Error generating upload url: {e}")
        return error_response("Internal Server Error", 500)
