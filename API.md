# API Documentation

Complete reference for the Kirana Cash Flow Underwriting System API.

## Base URL

```
http://localhost:8000          # Local development
https://kirana-prod.up.railway.app  # Production
```

## Authentication

Currently, no authentication required. For production, implement:
- API Key authentication
- JWT tokens
- Rate limiting

## Endpoints

### 1. Health Check

**GET** `/health`

Check if API is running and healthy.

**Response:**
```json
{
  "status": "healthy",
  "service": "Kirana Cash Flow Underwriting System",
  "version": "1.0.0"
}
```

**Status Code:** `200`

---

### 2. Analysis Endpoint

**POST** `/api/v1/analyze`

Analyze a kirana store using images and location.

**Request:**
```
Content-Type: multipart/form-data

Parameters:
- latitude (float, required): Store latitude (-90 to 90)
- longitude (float, required): Store longitude (-180 to 180)
- store_name (string, optional): Store name for reference
- images (file[], required): 3-4 store images (JPEG/PNG/WebP, max 10MB each)
```

**Example with cURL:**
```bash
curl -X POST http://localhost:8000/api/v1/analyze \
  -F "latitude=28.7041" \
  -F "longitude=77.1025" \
  -F "store_name=My Store" \
  -F "images=@image1.jpg" \
  -F "images=@image2.jpg" \
  -F "images=@image3.jpg"
```

**Example with Python:**
```python
import requests

files = [
    ('images', open('image1.jpg', 'rb')),
    ('images', open('image2.jpg', 'rb')),
    ('images', open('image3.jpg', 'rb')),
]

data = {
    'latitude': 28.7041,
    'longitude': 77.1025,
    'store_name': 'My Store',
}

response = requests.post(
    'http://localhost:8000/api/v1/analyze',
    files=files,
    data=data,
)

print(response.json())
```

**Example with JavaScript:**
```javascript
const formData = new FormData();
formData.append('latitude', 28.7041);
formData.append('longitude', 77.1025);
formData.append('store_name', 'My Store');
formData.append('images', imageFile1);
formData.append('images', imageFile2);
formData.append('images', imageFile3);

const response = await fetch('http://localhost:8000/api/v1/analyze', {
    method: 'POST',
    body: formData,
});

const result = await response.json();
console.log(result);
```

**Response (200 OK):**
```json
{
  "daily_sales_range": [5000, 8000],
  "monthly_revenue_range": [150000, 240000],
  "monthly_income_range": [18000, 28800],
  "confidence_score": 0.75,
  "resale_potential_index": 65.5,
  "time_to_liquidate_days": [15, 45],
  "recommendation": "pre_approve",
  "key_drivers": [
    {
      "factor": "Location Tier",
      "impact": "positive",
      "contribution": 0.25,
      "description": "High footfall and catchment density"
    },
    {
      "factor": "Shelf Density Index",
      "impact": "positive",
      "contribution": 0.20,
      "description": "Shelf utilization at 75%"
    },
    {
      "factor": "SKU Diversity",
      "impact": "neutral",
      "contribution": 0.15,
      "description": "Product variety score: 55/100"
    },
    {
      "factor": "Competition Level",
      "impact": "neutral",
      "contribution": 0.15,
      "description": "5 competing stores within 1km"
    },
    {
      "factor": "Store Condition",
      "impact": "positive",
      "contribution": 0.15,
      "description": "Cleanliness and maintenance score: 80/100"
    },
    {
      "factor": "Risk Profile",
      "impact": "positive",
      "contribution": 0.10,
      "description": "0 risk flags identified"
    }
  ],
  "risk_flags": [],
  "analysis_timestamp": "2024-01-15T10:30:00.000Z"
}
```

**Error Responses:**

**400 Bad Request** - Invalid input
```json
{
  "detail": "At least one image is required"
}
```

**400 Bad Request** - Invalid coordinates
```json
{
  "detail": "Invalid latitude: 100"
}
```

**400 Bad Request** - Invalid image format
```json
{
  "detail": "Invalid image format: image/bmp. Allowed: JPEG, PNG, WebP"
}
```

**413 Payload Too Large** - Image file too large
```json
{
  "detail": "Image too large: image.jpg. Max 10MB"
}
```

**500 Internal Server Error** - Processing error
```json
{
  "detail": "Error analyzing image: invalid image format"
}
```

---

## Response Schema

### UnderwritingResult

```typescript
{
  // Financial Estimates
  daily_sales_range: [number, number]           // [min, max] in ₹
  monthly_revenue_range: [number, number]       // [min, max] in ₹
  monthly_income_range: [number, number]        // [min, max] in ₹ (after COGS)
  
  // Scoring
  confidence_score: number                      // 0.3 - 0.9
  resale_potential_index: number                // 0 - 100
  
  // Timeline
  time_to_liquidate_days: [number, number]      // [min, max] days to sell inventory
  
  // Recommendation
  recommendation: string                        // "pre_approve" | "verify" | "reject"
  
  // Analysis Drivers
  key_drivers: KeyDriver[]                      // List of factors influencing decision
  
  // Risk Assessment
  risk_flags: RiskFlag[]                        // List of identified risks
  
  // Metadata
  analysis_timestamp: string                    // ISO 8601 timestamp
}
```

### KeyDriver

```typescript
{
  factor: string                                // Driver name
  impact: string                                // "positive" | "negative" | "neutral"
  contribution: number                          // 0.0 - 1.0 (sum = 1.0)
  description: string                           // Human-readable explanation
}
```

### RiskFlag

```typescript
{
  flag: string                                  // Risk identifier
  severity: string                              // "low" | "medium" | "high" | "critical"
  description: string                           // Risk explanation
}
```

---

## Status Codes

| Code | Meaning | Action |
|------|---------|--------|
| 200 | Success | Use response data |
| 400 | Bad Request | Check input parameters |
| 413 | Payload Too Large | Reduce image size |
| 500 | Server Error | Check logs, retry later |

---

## Rate Limiting

Currently no rate limits. For production:
- Implement: 100 requests/minute per API key
- Error: `429 Too Many Requests`

---

## Recommendations Guide

### Pre-Approve (✓)
- Confidence: 70-90%
- Risks: None or low severity
- Action: Proceed with opportunity
- Examples: High footfall, good inventory, no fraud signals

### Verify (⚠)
- Confidence: 40-70%
- Risks: Medium or multiple low severity
- Action: Manual review recommended
- Examples: Mixed signals, inventory mismatch, poor conditions

### Reject (✕)
- Confidence: < 40%
- Risks: High or critical severity
- Action: Decline opportunity
- Examples: Fraud signals, poor condition, low sales potential

---

## Performance

- **Response Time**: 3-5 seconds typical
- **Timeout**: 30 seconds maximum
- **Max File Size**: 10MB per image
- **Max Images**: 4

---

## Error Handling

All errors return JSON:
```json
{
  "detail": "Error description"
}
```

Suggested client-side handling:
```javascript
try {
  const response = await fetch('/api/v1/analyze', { /* ... */ });
  if (!response.ok) {
    const error = await response.json();
    console.error('Error:', error.detail);
  }
  const data = await response.json();
  // Use data
} catch (error) {
  console.error('Network error:', error);
}
```

---

## Testing

### Manual Testing
```bash
# Via Swagger UI
http://localhost:8000/docs

# Via ReDoc
http://localhost:8000/redoc
```

### Automated Testing
```bash
# Test health
curl http://localhost:8000/health

# Test with sample data
./test_api.sh
```

---

## Best Practices

1. **Input Validation**
   - Validate coordinates before sending
   - Check image formats and sizes
   - Provide meaningful error messages

2. **Error Handling**
   - Always check response status
   - Implement retry logic for network errors
   - Log errors for debugging

3. **Performance**
   - Cache results when possible
   - Use appropriate timeouts
   - Monitor response times

4. **Security** (Production)
   - Use HTTPS only
   - Implement API key authentication
   - Add rate limiting
   - Enable CORS appropriately

---

For integration examples, see `frontend/app.js`
