import asyncio
from app.db.client import db
from app.models.hotel import Hotel

async def check_hotels():
    hotels = await db.hotels.find({"location": "Hyderabad"}).to_list(length=100)
    print(f"Found {len(hotels)} hotels in Hyderabad:")
    for hotel in hotels:
        print(f"- {hotel['name']}")

if __name__ == "__main__":
    asyncio.run(check_hotels())
