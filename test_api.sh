#!/bin/bash
# Simple API test script for Kirana underwriting system

API_URL="http://localhost:8000"

echo "🧪 Testing Kirana Cash Flow Underwriting API"
echo "==========================================="
echo ""

# Test 1: Health Check
echo "1️⃣  Testing Health Endpoint..."
curl -s "$API_URL/health" | python -m json.tool
echo ""
echo "---"
echo ""

# Test 2: API Documentation
echo "2️⃣  API Documentation available at:"
echo "  - Swagger UI: $API_URL/docs"
echo "  - ReDoc: $API_URL/redoc"
echo ""
echo "---"
echo ""

# Test 3: Sample Analysis Request
echo "3️⃣  To test analysis, use this curl command:"
echo ""
echo "curl -X POST $API_URL/api/v1/analyze \\"
echo "  -F 'latitude=28.7041' \\"
echo "  -F 'longitude=77.1025' \\"
echo "  -F 'store_name=Sample Store' \\"
echo "  -F 'images=@/path/to/image1.jpg' \\"
echo "  -F 'images=@/path/to/image2.jpg' \\"
echo "  -F 'images=@/path/to/image3.jpg'"
echo ""
echo "---"
echo ""

# Test 4: Python Example
echo "4️⃣  Python test script:"
cat << 'EOF'

import requests

# Prepare files
files = [
    ('images', open('image1.jpg', 'rb')),
    ('images', open('image2.jpg', 'rb')),
    ('images', open('image3.jpg', 'rb')),
]

data = {
    'latitude': 28.7041,
    'longitude': 77.1025,
    'store_name': 'Test Store',
}

# Send request
response = requests.post(
    'http://localhost:8000/api/v1/analyze',
    files=files,
    data=data,
)

# Print results
print(response.json())

EOF

echo ""
echo "==========================================="
echo "✓ Tests completed!"
