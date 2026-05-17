"""
Lightweight smoke tests for the KiranaFlow API.

Usage:
  python test_api.py
  API_URL=http://localhost:8000 python test_api.py

Place 3-4 sample images in ./test_images to run the analysis endpoint test.
"""

import os
import sys
from pathlib import Path
from typing import List

import requests


API_BASE_URL = os.getenv("API_URL", "http://localhost:8000")
TEST_IMAGES_DIR = Path("./test_images")

TEST_COORDINATES = {
    "store_name": "Delhi Demo Store",
    "latitude": 28.7041,
    "longitude": 77.1025,
}


def test_health() -> bool:
    print("Testing health endpoint...")
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        response.raise_for_status()
    except Exception as exc:
        print(f"  FAIL: {exc}")
        return False

    data = response.json()
    print(f"  PASS: {data['service']} v{data['version']} is {data['status']}")
    return True


def find_test_images() -> List[Path]:
    if not TEST_IMAGES_DIR.exists():
        return []

    images: List[Path] = []
    for pattern in ("*.jpg", "*.jpeg", "*.png", "*.webp"):
        images.extend(TEST_IMAGES_DIR.glob(pattern))

    return sorted(images)[:4]


def test_error_handling() -> bool:
    print("Testing validation errors...")
    cases = [
        ("missing latitude", {"longitude": 77.1025}),
        ("invalid latitude", {"latitude": 100, "longitude": 77.1025}),
        ("invalid longitude", {"latitude": 28.7041, "longitude": 200}),
    ]

    passed = 0
    for name, data in cases:
        response = requests.post(f"{API_BASE_URL}/api/v1/analyze", data=data, timeout=5)
        if response.status_code >= 400:
            print(f"  PASS: {name}")
            passed += 1
        else:
            print(f"  FAIL: {name} should have been rejected")

    return passed == len(cases)


def test_analysis(image_paths: List[Path]) -> bool:
    print("Testing analysis endpoint...")
    if len(image_paths) < 3:
        print(f"  SKIP: add 3-4 images to {TEST_IMAGES_DIR.resolve()}")
        return True

    files = []
    handles = []
    try:
        for path in image_paths:
            handle = path.open("rb")
            handles.append(handle)
            files.append(("images", (path.name, handle, "image/jpeg")))

        response = requests.post(
            f"{API_BASE_URL}/api/v1/analyze",
            data=TEST_COORDINATES,
            files=files,
            timeout=30,
        )
        response.raise_for_status()
    except Exception as exc:
        print(f"  FAIL: {exc}")
        return False
    finally:
        for handle in handles:
            handle.close()

    result = response.json()
    print(f"  PASS: recommendation={result['recommendation']}")
    print(
        "  Monthly income: "
        f"INR {result['monthly_income_range'][0]:.0f}-"
        f"INR {result['monthly_income_range'][1]:.0f}"
    )
    return True


def main() -> int:
    print("KiranaFlow API smoke tests")
    print(f"API URL: {API_BASE_URL}")

    health_ok = test_health()
    if not health_ok:
        return 1

    validation_ok = test_error_handling()
    analysis_ok = test_analysis(find_test_images())

    if health_ok and validation_ok and analysis_ok:
        print("All available tests passed.")
        return 0

    print("Some tests failed.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
