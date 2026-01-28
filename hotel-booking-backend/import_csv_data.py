import csv
import asyncio
import os
import sys

# Add current directory to path so it can find 'app'
sys.path.append(os.getcwd())

from app.db.client import db
from app.models.hotel import Hotel, LocationCoordinates
from datetime import datetime, timezone

async def import_csv(file_path):
    print(f"Starting import from {file_path}...")
    hotels_to_insert = []
    
    if not os.path.exists(file_path):
        print(f"Error: File {file_path} not found.")
        return

    with open(file_path, mode='r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                amenities = [a.strip() for a in row['amenities'].split(';')] if row['amenities'] else []
                
                coords = None
                if row.get('latitude') and row.get('longitude'):
                    try:
                        coords = {
                            "lat": float(row['latitude']),
                            "lng": float(row['longitude'])
                        }
                    except:
                        pass

                hotel_data = {
                    "name": row['hotel_name'],
                    "description": f"Experience luxury and comfort at {row['hotel_name']} located in the heart of {row['area']}, {row['city']}.",
                    "location": row['city'],
                    "area": row['area'],
                    "address": row['address'],
                    "phone": row['phone'],
                    "price_per_night": float(row['price_per_night_inr']),
                    "amenities": amenities,
                    "rating": float(row['rating']) if row.get('rating') else 0.0,
                    "star_category": row.get('star_category'),
                    "location_coords": coords,
                    "source": row.get('source', 'csv_import'),
                    "created_at": datetime.now(timezone.utc),
                    "updated_at": datetime.now(timezone.utc)
                }
                hotels_to_insert.append(hotel_data)
            except Exception as e:
                print(f"Skipping row due to error: {e}")

    if hotels_to_insert:
        print(f"Found {len(hotels_to_insert)} hotels. Inserting into DB...")
        # Clear existing collection to avoid duplicates if that's what user wants
        # await db.hotels.delete_many({}) 
        result = await db.hotels.insert_many(hotels_to_insert)
        print(f"Successfully imported {len(result.inserted_ids)} hotels.")
    else:
        print("No hotels found to insert.")

if __name__ == "__main__":
    # The CSV is in the parent directory
    csv_path = os.path.join("..", "hyderabad_hotels_sample.csv")
    asyncio.run(import_csv(csv_path))
