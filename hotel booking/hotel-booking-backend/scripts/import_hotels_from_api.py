import asyncio
import os
from datetime import datetime, timezone
from typing import Any, Dict, List, Optional

import requests
from motor.motor_asyncio import AsyncIOMotorClient

# Allow running as a script from repo root or scripts dir
import sys
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
REPO_ROOT = os.path.dirname(SCRIPT_DIR)
if REPO_ROOT not in sys.path:
    sys.path.insert(0, REPO_ROOT)

from app.core.config import settings  # noqa: E402


def fetch_hotels() -> List[Dict[str, Any]]:
    """Fetch raw hotel data from an external API.

    Environment variables:
      HOTEL_API_URL           - required, endpoint returning hotel data.
      HOTEL_API_KEY           - optional, API key/token.
      HOTEL_API_KEY_HEADER    - optional, header name for the key (default: X-API-Key).
      HOTEL_API_HOST_HEADER   - optional, host header (some RapidAPI endpoints need this).
    """
    api_url = os.getenv("HOTEL_API_URL")
    if not api_url:
        raise ValueError("HOTEL_API_URL is required")

    headers = {}
    api_key = os.getenv("HOTEL_API_KEY")
    if api_key:
        key_header = os.getenv("HOTEL_API_KEY_HEADER", "X-API-Key")
        headers[key_header] = api_key

    host_header = os.getenv("HOTEL_API_HOST_HEADER")
    if host_header:
        headers["X-RapidAPI-Host"] = host_header

    resp = requests.get(api_url, headers=headers, timeout=30)
    resp.raise_for_status()
    data = resp.json()

    # The API may return a dict with a list under a key; handle both list/dict.
    if isinstance(data, list):
        return data
    if isinstance(data, dict):
        # Try to find the first list value
        for val in data.values():
            if isinstance(val, list):
                return val
    raise ValueError("Unexpected API response format; expected list of hotels")


def to_hotel_doc(item: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    """Map an API item into our Hotel schema. Skip if required fields missing."""
    name = (
        item.get("name")
        or item.get("hotel_name")
        or item.get("property_name")
    )
    location = (
        item.get("location")
        or item.get("city")
        or item.get("address", {}).get("city")
    )
    price = item.get("price_per_night") or item.get("price")

    description = (
        item.get("description")
        or item.get("summary")
        or item.get("short_description")
    )

    if not (name and location and price and description):
        return None

    amenities = item.get("amenities") or []
    if isinstance(amenities, str):
        amenities = [a.strip() for a in amenities.split(",") if a.strip()]

    # Try to find coordinates if available
    lat = (
        item.get("lat")
        or item.get("latitude")
        or item.get("location", {}).get("lat") if isinstance(item.get("location"), dict) else None
    )
    lng = (
        item.get("lng")
        or item.get("lon")
        or item.get("longitude")
        or item.get("location", {}).get("lng") if isinstance(item.get("location"), dict) else None
    )
    coords = None
    try:
        if lat is not None and lng is not None:
            coords = {"lat": float(lat), "lng": float(lng)}
    except (TypeError, ValueError):
        coords = None

    rating = item.get("rating") or item.get("stars") or 0
    try:
        rating = float(rating)
    except (TypeError, ValueError):
        rating = 0

    review_count = item.get("review_count") or item.get("reviews") or 0
    try:
        review_count = int(review_count)
    except (TypeError, ValueError):
        review_count = 0

    image_url = (
        item.get("image_url")
        or item.get("image")
        or (item.get("images") or [None])[0] if isinstance(item.get("images"), list) else None
    )

    now = datetime.now(timezone.utc)
    return {
        "name": str(name),
        "description": str(description),
        "location": str(location),
        "price_per_night": float(price),
        "amenities": amenities,
        "rating": rating,
        "review_count": review_count,
        "location_coords": coords,
        "image_url": image_url,
        "created_at": now,
        "updated_at": now,
    }


async def import_hotels():
    client = AsyncIOMotorClient(settings.MONGODB_URL)
    db = client[settings.DB_NAME]

    raw_items = fetch_hotels()
    docs = []
    for item in raw_items:
        if not isinstance(item, dict):
            continue
        doc = to_hotel_doc(item)
        if doc:
            docs.append(doc)

    if not docs:
        raise ValueError("No valid hotels parsed from API response")

    # Replace existing data; adjust as needed
    await db.hotels.delete_many({})
    res = await db.hotels.insert_many(docs)
    print(f"Inserted {len(res.inserted_ids)} hotels from API")
    client.close()


if __name__ == "__main__":
    asyncio.run(import_hotels())

