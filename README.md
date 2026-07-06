# Drone Inspection Backend

Serverless backend service for Vecros drone-based WMS/inspection SaaS application.

## 1. Architecture

```text
Client (Web/Mobile)
       │
       │ (REST APIs & Presigned URLs)
       ▼
  API Gateway
       │
       │ (Routes requests)
       ▼
   AWS Lambda ────► (Writes IMAGE metadata & Generates URL) ──┐
       │ (7 Handlers)                                         │
       │                                                      ▼
       │ (Reads/Writes data)                            Amazon S3
       ▼                                         (Stores Image Files, CORS enabled)
Amazon DynamoDB
(Single Table + GSI1)
```

## 2. DynamoDB Data Model (Single-Table Design)

Table Name: `DroneInspectionTable` (PAY_PER_REQUEST)

| Entity / Item Type | PK | SK | GSI1PK | GSI1SK | Attributes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Warehouse** | `WAREHOUSE#<id>` | `METADATA` | - | - | `warehouseId`, `name`, `location` |
| **Drone** | `WAREHOUSE#<wh_id>` | `DRONE#<id>` | `DRONE#<id>` | `METADATA` | `droneId`, `warehouseId`, `model` |
| **Inspection** | `WAREHOUSE#<wh_id>` | `INSPECTION#<id>` | `DRONE#<drone_id>` | `INSPECTION#<id>` | `inspectionId`, `warehouseId`, `droneId`, `details`, `createdAt` |
| **Image** | `INSPECTION#<insp_id>` | `IMAGE#<id>` | - | - | `imageId`, `inspectionId`, `objectKey`, `status`, `createdAt` |

## 3. Access Patterns

| API Endpoint | Access Pattern | Key Condition Expression |
| :--- | :--- | :--- |
| `POST /warehouses` | Put Warehouse | `PutItem` |
| `POST /warehouses/{wh_id}/drones` | Put Drone, Get Warehouse | `PutItem`, `GetItem (PK=WAREHOUSE#<id>, SK=METADATA)` |
| `POST /inspections` | Put Inspection, Get Warehouse/Drone | `PutItem`, `GetItem (Warehouse)`, `GetItem (Drone)` |
| `GET /warehouses/{wh_id}/inspections` | List inspections by warehouse | `Query (Table): PK = WAREHOUSE#<id> AND SK begins_with INSPECTION#` |
| `GET /drones/{drone_id}/inspections` | List inspections by drone | `Query (GSI1): GSI1PK = DRONE#<id> AND GSI1SK begins_with INSPECTION#` |
| `POST /inspections/{id}/images/upload-url` | Put Image metadata | `PutItem (PK=INSPECTION#<id>, SK=IMAGE#<image_id>)` |
| `GET /inspections/{id}/images` | List images for an inspection | `Query (Table): PK = INSPECTION#<id> AND SK begins_with IMAGE#` |

## 4. Deployment Steps

This project uses AWS SAM (Serverless Application Model).

1. Build the SAM application:
   ```bash
   sam build
   ```

2. Deploy to AWS:
   ```bash
   sam deploy --guided
   ```
   Follow the prompts to configure your deployment (stack name, region, capabilities). Note the `ApiEndpoint` output after a successful deployment.

## 5. Example API Requests (cURL)

Replace `API_URL` with your deployed API Gateway endpoint or local endpoint (e.g., `http://127.0.0.1:3000`).

**1. Create a Warehouse**
```bash
curl -X POST API_URL/warehouses \
  -H "Content-Type: application/json" \
  -d '{"name": "Main Warehouse", "location": "New York"}'
# Returns: {"warehouseId": "wh-uuid", ...}
```

**2. Create a Drone**
```bash
curl -X POST API_URL/warehouses/<warehouseId>/drones \
  -H "Content-Type: application/json" \
  -d '{"model": "DJI Matrice 300 RTK"}'
# Returns: {"droneId": "drone-uuid", ...}
```

**3. Create an Inspection**
```bash
curl -X POST API_URL/inspections \
  -H "Content-Type: application/json" \
  -d '{"warehouseId": "<warehouseId>", "droneId": "<droneId>", "details": "Routine roof inspection"}'
# Returns: {"inspectionId": "insp-uuid", ...}
```

**4. List Inspections by Warehouse**
```bash
curl API_URL/warehouses/<warehouseId>/inspections
```

**5. List Inspections by Drone**
```bash
curl API_URL/drones/<droneId>/inspections
```

**6. Generate S3 Pre-signed Upload URL**
```bash
curl -X POST API_URL/inspections/<inspectionId>/images/upload-url
# Returns: {"uploadUrl": "https://bucket.s3.region.amazonaws.com/...", "imageId": "image-uuid", ...}
```

**7. Upload Image to S3 (Using the pre-signed URL)**
```bash
curl -X PUT -T your-image.jpg -H "Content-Type: image/jpeg" "<uploadUrl>"
```

**8. List Images for an Inspection**
```bash
curl API_URL/inspections/<inspectionId>/images
```

## 6. Design Trade-offs

### Single-Table vs Multi-Table
**Why Single-Table:** Using a single table minimizes infrastructure overhead and reduces AWS costs by pooling read/write capacity. It is optimized for the known access patterns (querying inspections by warehouse or drone). It uses a GSI to support the inverted index for drone-specific queries.
**Trade-offs:** The learning curve and data modeling complexity are higher than multi-table SQL-like models. Adding new, unexpected access patterns in the future might require data migration or adding new GSIs.

### UUIDs vs Auto-incrementing IDs
**Why UUIDs:** UUIDv4 is used for IDs because it eliminates the need for a centralized counter (which creates a bottleneck in distributed systems like DynamoDB). They are natively stateless and secure against enumeration attacks.
**Trade-offs:** UUIDs are longer than integers and occupy more storage space.

### Pre-signed URLs vs Lambda-proxied Uploads
**Why Pre-signed URLs:** Lambda has a 6MB payload limit and is billed by execution time. Proxied uploads force the Lambda to stay alive while transferring heavy image bytes, leading to higher costs and potential timeouts. Pre-signed URLs offload the heavy lifting directly to S3, bypassing API Gateway limits and minimizing compute time.
**Trade-offs:** Requires the client to make two network requests (one for the URL, one for the upload). The client must exactly match the headers (e.g. `Content-Type`) specified during URL generation.
