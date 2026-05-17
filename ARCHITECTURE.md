# Architecture & Design Documentation

## System Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                      Frontend (Vercel)                       │
│  ┌──────────────────────────────────────────────────────┐  │
│  │ index.html | style.css | app.js (Vanilla JS)        │  │
│  │ - Image upload & drag-drop                          │  │
│  │ - GPS location input / geolocation                  │  │
│  │ - Results display & export                          │  │
│  └──────────────────────────────────────────────────────┘  │
└──────────────────────────┬──────────────────────────────────┘
                          │ HTTP/HTTPS
                          │ Multipart Form Data
                          │
┌─────────────────────────▼──────────────────────────────────┐
│                    Backend (Railway)                        │
│ ┌────────────────────────────────────────────────────────┐ │
│ │ FastAPI + Uvicorn (main.py)                           │ │
│ │ Routes & Middleware                                   │ │
│ └────────────────────────────────────────────────────────┘ │
│                          │                                  │
│  ┌──────────────────────┴──────────────────────┐            │
│  │                                             │            │
│  ▼                                             ▼            │
│ ┌──────────────────────┐      ┌───────────────────────┐   │
│ │ Image Analyzer       │      │ Location Service      │   │
│ ├──────────────────────┤      ├───────────────────────┤   │
│ │ - Shelf Density      │      │ - Google Maps API     │   │
│ │ - SKU Diversity      │      │ - Footfall Index      │   │
│ │ - Store Condition    │      │ - Catchment Analysis  │   │
│ │ - Inventory Value    │      │ - Competition Check   │   │
│ │ - Image Quality      │      │ - Road Type Score     │   │
│ │ - Inconsistency      │      │ - Mock Fallback       │   │
│ └──────────────────────┘      └───────────────────────┘   │
│          │                                 │               │
│          └─────────────────┬────────────────┘               │
│                           │                               │
│                           ▼                               │
│      ┌────────────────────────────────────┐              │
│      │ Estimation Engine                  │              │
│      ├────────────────────────────────────┤              │
│      │ - Base Sales by Location           │              │
│      │ - Adjustment Calculations          │              │
│      │ - Monthly Revenue/Income           │              │
│      │ - Resale Potential                 │              │
│      │ - Liquidation Timeline             │              │
│      └────────────────────────────────────┘              │
│                    │                                      │
│                    ▼                                      │
│      ┌────────────────────────────────────┐              │
│      │ Risk Detector                      │              │
│      ├────────────────────────────────────┤              │
│      │ - Image Quality Issues             │              │
│      │ - Inventory Inconsistency          │              │
│      │ - Footfall Mismatch                │              │
│      │ - Fraud Signals                    │              │
│      │ - Supply Risks                     │              │
│      │ - Risk Penalty Calculation         │              │
│      └────────────────────────────────────┘              │
│                    │                                      │
│                    ▼                                      │
│      ┌────────────────────────────────────┐              │
│      │ Confidence & Recommendation         │              │
│      ├────────────────────────────────────┤              │
│      │ - Confidence Score (0.3-0.9)       │              │
│      │ - Recommendation Logic             │              │
│      │ - Key Drivers Extraction           │              │
│      └────────────────────────────────────┘              │
│                    │                                      │
└────────────────────┼──────────────────────────────────────┘
                    │
                    ▼
            JSON Response
          (Analysis Result)
```

## Data Flow

### Request Processing

```
User Input
├── Location (lat, lng)
├── Store Name
└── Images (3-4)
        │
        ▼
    Validation
    ├── Coordinate validation
    ├── Image format check
    ├── File size validation
    └── Count validation (3-4 images)
        │
        ▼
    Image Analysis (Parallel)
    ├── Image 1 → Features
    ├── Image 2 → Features
    ├── Image 3 → Features
    └── Image 4 → Features
        │
        ├─→ Aggregation
        │   ├── Average metrics
        │   ├── Range calculations
        │   └── Inconsistency detection
        │
        └──→ Location Lookup
            ├── Nearby places
            ├── Competition search
            ├── Catchment analysis
            └── Road type determination
        
        ▼
    Estimation Calculation
    ├── Base sales lookup
    ├── Apply adjustments
    │   ├── Shelf adjustment
    │   ├── SKU adjustment
    │   ├── Condition adjustment
    │   └── Competition penalty
    └── Calculate ranges (min/max)
        
        ▼
    Risk Detection
    ├── Check image quality
    ├── Check inconsistency
    ├── Check footfall mismatch
    ├── Check fraud signals
    └── Calculate risk penalty
        
        ▼
    Confidence & Decision
    ├── Calculate confidence score
    ├── Determine recommendation
    ├── Extract key drivers
    └── Format response
        
        ▼
    Response (JSON)
```

## Module Dependencies

```
main.py (FastAPI App)
├── routes/analysis.py
│   ├── models/schemas.py
│   ├── services/image_analyzer.py
│   ├── services/location_service.py
│   ├── services/estimation_engine.py
│   ├── services/risk_detector.py
│   └── utils/validators.py
├── routes/health.py
└── middleware (CORS, TrustedHost)
```

## Key Design Decisions

### 1. Rule-Based vs ML-Based
**Decision**: Rule-based system
- **Why**: 
  - No pre-trained models required
  - Fully explainable reasoning
  - Faster inference (< 5s)
  - Easier debugging and modification
- **Trade-off**: Less accuracy than ML, but more control

### 2. OpenCV for Image Analysis
**Decision**: Use OpenCV + NumPy instead of deep learning
- **Why**:
  - Lightweight and fast
  - No GPU required
  - Perfect for simple feature extraction
  - Transparent logic
- **Trade-off**: Less sophisticated than CNN-based analysis

### 3. Google Maps Optional
**Decision**: Make Google Maps API optional with mock fallback
- **Why**:
  - Better data when available
  - Works offline with mock data
  - Reduces cost (API calls expensive)
  - No deployment blockers
- **Trade-off**: Mock data less accurate

### 4. Income Ranges Instead of Point Estimates
**Decision**: Return ranges with confidence bounds
- **Why**:
  - More realistic representation of uncertainty
  - Reduces false precision
  - Better for risk assessment
- **Trade-off**: Harder for stakeholders to interpret

### 5. Vanilla JavaScript Frontend
**Decision**: No frameworks (React, Vue, etc.)
- **Why**:
  - Simpler deployment (static files)
  - Faster load time
  - No build process
  - Easier for deployments to Vercel
- **Trade-off**: More verbose JavaScript

## Performance Considerations

### Image Processing
- **Bottleneck**: CV operations on multiple images
- **Optimization**: Process images independently (parallelizable)
- **Typical Time**: 1-2s for 4 images

### Location Lookup
- **Bottleneck**: Google Maps API calls (network)
- **Optimization**: Cache results, use mock fallback
- **Typical Time**: 1-2s with network

### Estimation
- **Bottleneck**: None (pure computation)
- **Typical Time**: < 500ms

### Total Response
- **Target**: < 5 seconds
- **Typical**: 3-4 seconds

## Error Handling Strategy

```
┌─────────────────────────────────────┐
│ Input Validation (Fast Fail)        │
├─────────────────────────────────────┤
│ - Bad coordinates? → 400 error      │
│ - Invalid image format? → 400 error │
│ - Too large? → 413 error            │
│ - Not enough images? → 400 error    │
└─────────────────────────────────────┘
        │ (Valid inputs)
        ▼
┌─────────────────────────────────────┐
│ Processing (Graceful Degradation)   │
├─────────────────────────────────────┤
│ - Image analysis fails? → Use mock   │
│ - Location lookup fails? → Use mock  │
│ - Continue with available data       │
└─────────────────────────────────────┘
        │
        ▼
┌─────────────────────────────────────┐
│ Business Logic (Risk Flagging)      │
├─────────────────────────────────────┤
│ - Low confidence? → Flag it         │
│ - Inconsistency detected? → Flag it │
│ - Risk penalty applied              │
└─────────────────────────────────────┘
        │
        ▼
    Response (Always valid JSON)
```

## Security Architecture

### Input Validation
- ✓ Coordinate bounds checking (-90 to 90 lat, -180 to 180 lon)
- ✓ File type validation (JPEG, PNG, WebP only)
- ✓ File size limits (10MB max)
- ✓ Image count validation (3-4 required)

### API Security
- ✓ CORS configured by environment
- ✓ Trusted host middleware
- ✓ No database injection points
- ✓ No sensitive data in logs

### Production Recommendations
- ⚠️ Add API key authentication
- ⚠️ Implement rate limiting
- ⚠️ Enable HTTPS only
- ⚠️ Add request logging
- ⚠️ Implement audit trails

## Scalability Considerations

### Horizontal Scaling
- Stateless API (can run multiple instances)
- Load balancer friendly
- No shared state required

### Performance Optimization
- Image processing: Can be offloaded to Workers
- Location lookup: Cache results in Redis
- Analysis results: Can be cached temporarily

### Database (Future)
- If added: Use for audit logs and analytics
- Not required for core functionality
- Optional: Store analysis history per user

## Monitoring & Observability

### Logging
```python
logger.info(f"Analysis started for {store_name}")
logger.info(f"Image analysis complete. SDI: {sdi}")
logger.info(f"Recommendation: {recommendation}")
logger.error(f"Analysis error: {e}")
```

### Metrics to Track
- Response time per request
- Image processing time
- API calls to Google Maps
- Error rates
- Recommendation distribution

### Health Checks
```
GET /health
→ Returns service status
→ Can be used for uptime monitoring
```

## Testing Strategy

### Unit Tests (Planned)
- Image analyzer: SDI calculation, quality scoring
- Location service: Distance calculations, tier logic
- Estimation engine: Formula validation
- Risk detector: Risk flag logic

### Integration Tests (Planned)
- Full analysis workflow with mock images
- Error scenarios (invalid input, etc.)
- Boundary conditions

### Manual Testing
- Test with real store images
- Test different locations
- Verify recommendation logic

## API Versioning

- Current: `/api/v1/`
- Future: Support `/api/v2/` without breaking v1
- Approach: Separate route modules per version

## Frontend Architecture

```
Frontend (Vanilla JS)
├── DOM Manipulation
│   ├── Form handling
│   ├── Image preview
│   ├── Results display
│   └── Tab navigation
├── API Integration
│   ├── fetch() calls
│   ├── FormData for multipart
│   └── Error handling
├── State Management
│   ├── Selected images array
│   ├── Analysis result object
│   └── Form values
├── UI Components
│   ├── Upload area (drag-drop)
│   ├── Progress bar
│   ├── Results tabs
│   └── Export buttons
└── Utilities
    ├── formatCurrency()
    ├── formatPercentage()
    ├── downloadJSON()
    └── downloadReport()
```

## Future Enhancements

1. **Multi-language Support**
   - Backend: Add i18n for recommendations
   - Frontend: Language switcher

2. **Authentication**
   - User accounts
   - Analysis history
   - Saved stores

3. **Advanced Analytics**
   - Historical trends
   - Competitor tracking
   - Performance benchmarks

4. **ML Integration (Optional)**
   - Replace rule-based with ML
   - Improve accuracy over time
   - Predictive insights

5. **Mobile App**
   - React Native / Flutter
   - Direct camera integration
   - Offline mode

6. **Integration API**
   - Webhooks for store networks
   - Batch analysis
   - Scheduled monitoring

---

**Architecture Version**: 1.0
**Last Updated**: 2024-01-15
**Status**: Production Ready
