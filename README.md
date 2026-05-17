# KiranaFlow

KiranaFlow is a FastAPI and vanilla JavaScript underwriting prototype that estimates kirana store cash flow from store shelf images and GPS coordinates. It combines computer-vision signals, location intelligence, rule-based financial modelling, and risk checks into a transparent underwriting recommendation.

## Why This Project Matters

Small retailers often lack formal financial statements, which makes lending decisions slow and manual. KiranaFlow demonstrates how alternative data can produce an explainable first-pass estimate for daily sales, monthly revenue, monthly income, inventory liquidity, and verification risk.

## Highlights

- Upload 3-4 store images and GPS coordinates through a responsive browser UI.
- Extract visual signals such as shelf density, SKU diversity, image quality, store condition, refill signal, and inventory value range.
- Estimate local footfall, catchment density, road score, nearby amenities, and competition density.
- Calculate daily sales, monthly revenue, monthly income, resale potential, and time-to-liquidate ranges.
- Return explainable key drivers and risk flags for pre-approve, verify, or reject decisions.
- Export underwriting results as JSON or an HTML report.
- Runs locally, with Docker support and Railway/Vercel deployment notes.

## Tech Stack

Backend:
- Python 3.11
- FastAPI
- Pydantic v2
- OpenCV, NumPy, Pillow
- Requests and python-dotenv

Frontend:
- HTML5
- CSS3
- Vanilla JavaScript
- Drag-and-drop image upload, camera capture, tabs, report export

Deployment:
- Docker
- Railway-ready backend
- Static frontend deployable to Vercel or any static host

## Architecture

```text
frontend/
  index.html              Browser UI
  style.css               Responsive styling
  app.js                  Upload, API calls, results rendering, exports

backend/
  main.py                 FastAPI app and middleware
  routes/
    analysis.py           POST /api/v1/analyze
    health.py             GET /health
  services/
    image_analyzer.py     OpenCV-based image signals
    location_service.py   Google Maps integration with mock fallback
    estimation_engine.py  Cash-flow and liquidity calculations
    risk_detector.py      Risk flags and confidence penalty
  models/
    schemas.py            Pydantic request/response models
  utils/
    validators.py         Image and coordinate validation
```

## Quick Start

```bash
python -m venv myenv
myenv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python -m uvicorn backend.main:app --host 0.0.0.0 --port 8000 --reload
```

In a second terminal, serve the frontend:

```bash
python -m http.server 3000 --directory frontend
```

Open `http://localhost:3000` and use `http://localhost:8000/docs` for the API docs.

The app works without a Google Maps API key by using deterministic mock location intelligence. Add `GOOGLE_MAPS_API_KEY` in `.env` to enable live location lookups.

## Docker

```bash
docker-compose up --build
```

Backend: `http://localhost:8000`

API docs: `http://localhost:8000/docs`

## API

Health check:

```http
GET /health
```

Analyze store:

```http
POST /api/v1/analyze
Content-Type: multipart/form-data
```

Form fields:

- `latitude`: required float, between -90 and 90
- `longitude`: required float, between -180 and 180
- `store_name`: optional string
- `images`: required image files, 3-4 files, JPEG/PNG/WebP, max 10 MB each

Example:

```bash
curl -X POST http://localhost:8000/api/v1/analyze ^
  -F "latitude=28.7041" ^
  -F "longitude=77.1025" ^
  -F "store_name=Demo Kirana" ^
  -F "images=@shelf1.jpg" ^
  -F "images=@shelf2.jpg" ^
  -F "images=@shelf3.jpg"
```

Response includes:

- `daily_sales_range`
- `monthly_revenue_range`
- `monthly_income_range`
- `confidence_score`
- `resale_potential_index`
- `time_to_liquidate_days`
- `recommendation`
- `key_drivers`
- `risk_flags`
- `image_analysis`
- `location_intelligence`
- `cash_flow_details`

## Testing

Start the API locally, then run:

```bash
python test_api.py
```

For end-to-end analysis tests, place 3-4 sample images in `test_images/`.

## Environment

See `.env.example` for all supported variables.

Important variables:

- `HOST`
- `PORT`
- `GOOGLE_MAPS_API_KEY`
- `CORS_ORIGINS`
- `LOG_LEVEL`

For a deployed static frontend, set `window.KIRANAFLOW_CONFIG = { API_BASE_URL: "https://your-api.example.com" }` before loading `app.js`, or edit the fallback in `frontend/app.js`.

## CV Bullets

- Built KiranaFlow, a FastAPI underwriting prototype that estimates kirana cash flow from uploaded store images and GPS coordinates.
- Implemented OpenCV-based image feature extraction for shelf density, SKU diversity, image quality, inventory value range, refill signal, and store condition.
- Designed an explainable rule-based estimation engine that outputs revenue, income, confidence, resale potential, and time-to-liquidate ranges.
- Added location intelligence with Google Maps integration and deterministic mock fallback for local demos.
- Delivered a responsive vanilla JavaScript frontend with drag-and-drop image upload, camera capture, tabbed analysis results, and JSON/HTML report export.

## Notes

This is a decision-support prototype, not a production credit model. Real lending use would require calibrated training data, model validation, bias testing, audit logs, stronger fraud checks, authentication, and compliance review.
