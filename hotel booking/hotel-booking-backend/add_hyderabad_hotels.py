import asyncio
from app.db.client import db
from app.models.hotel import Hotel
from datetime import datetime

async def add_hyderabad_hotels():
    hotels_data = [
        # Luxury Hotels
        {
            "name": "Taj Falaknuma Palace",
            "description": "Experience the royal grandeur of the Nizams at this stunning palace hotel perched 2,000 feet above the city.",
            "location": "Hyderabad",
            "price_per_night": 450.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Heritage Walk", "Library"],
            "image_url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.3313, "lng": 78.4676}
        },
        {
            "name": "ITC Kohenur",
            "description": "A luxury collection hotel overlooking the Durgam Cheruvu lake, offering a blend of culture and modernity.",
            "location": "Hyderabad",
            "price_per_night": 250.0,
            "amenities": ["Lake View", "Pool", "Spa", "Bar", "Fitness Center"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4485, "lng": 78.3707}
        },
        {
            "name": "Park Hyatt Hyderabad",
            "description": "A 5-star luxury hotel with contemporary architecture, offering personalized service and sophisticated accommodations.",
            "location": "Hyderabad",
            "price_per_night": 200.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Business Center", "Gym"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4329, "lng": 78.4070}
        },
        {
            "name": "Taj Krishna",
            "description": "An iconic 5-star hotel in Banjara Hills, known for its legendary hospitality and fine dining experiences.",
            "location": "Hyderabad",
            "price_per_night": 220.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Garden", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4239, "lng": 78.4738}
        },
        {
            "name": "The Westin Hyderabad Mindspace",
            "description": "Contemporary luxury in Hitech City with signature Heavenly Beds and rejuvenating amenities.",
            "location": "Hyderabad",
            "price_per_night": 230.0,
            "amenities": ["Pool", "Spa", "Fitness Center", "Fine Dining", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1590490360182-c33d57733427?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4374, "lng": 78.3816}
        },
        
        # Upper Mid-Range Hotels
        {
            "name": "Novotel Hyderabad Convention Centre",
            "description": "Located in Hitech City, this hotel offers resort-like amenities and is adjacent to the convention center.",
            "location": "Hyderabad",
            "price_per_night": 150.0,
            "amenities": ["Pool", "Garden", "Bar", "Kids Club", "Meeting Rooms"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4692, "lng": 78.3725}
        },
        {
            "name": "Trident Hyderabad",
            "description": "Set in the heart of Hitech City, Trident Hyderabad offers elegant rooms and state-of-the-art facilities.",
            "location": "Hyderabad",
            "price_per_night": 180.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Fitness Center", "Lounge"],
            "image_url": "https://images.unsplash.com/photo-1571896349842-68c894913d3e?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4482, "lng": 78.3806}
        },
        {
            "name": "Radisson Blu Plaza Hotel",
            "description": "A premium business hotel in Banjara Hills with panoramic city views and excellent dining options.",
            "location": "Hyderabad",
            "price_per_night": 160.0,
            "amenities": ["Pool", "Gym", "Restaurant", "Bar", "Meeting Rooms"],
            "image_url": "https://images.unsplash.com/photo-1564501049412-61c2a3083791?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4122, "lng": 78.4689}
        },
        {
            "name": "Marriott Hotel Hyderabad",
            "description": "Modern hotel in Hitech City offering spacious rooms, multiple dining venues, and a rooftop pool.",
            "location": "Hyderabad",
            "price_per_night": 190.0,
            "amenities": ["Rooftop Pool", "Spa", "Multiple Restaurants", "Gym", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1561501900-3701fa6a0864?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4498, "lng": 78.3745}
        },
        {
            "name": "Sheraton Hyderabad Hotel",
            "description": "Upscale hotel in Gachibowli featuring contemporary design and extensive business facilities.",
            "location": "Hyderabad",
            "price_per_night": 175.0,
            "amenities": ["Pool", "Fitness Center", "Restaurant", "Lounge", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1596436889106-be35e843f974?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4404, "lng": 78.3527}
        },
        
        # Mid-Range Hotels
        {
            "name": "Lemon Tree Hotel Hitec City",
            "description": "Fresh and vibrant hotel in Hitech City offering comfortable rooms and cheerful service.",
            "location": "Hyderabad",
            "price_per_night": 100.0,
            "amenities": ["Restaurant", "Gym", "Bar", "Free WiFi", "Meeting Rooms"],
            "image_url": "https://images.unsplash.com/photo-1611892440504-42a792e24d32?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4520, "lng": 78.3817}
        },
        {
            "name": "The Park Hyderabad",
            "description": "Trendy boutique hotel in Somajiguda with contemporary design and vibrant ambiance.",
            "location": "Hyderabad",
            "price_per_night": 130.0,
            "amenities": ["Pool", "Nightclub", "Restaurant", "Bar", "Gym"],
            "image_url": "https://images.unsplash.com/photo-1584132967334-10e028bd69f7?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4239, "lng": 78.4556}
        },
        {
            "name": "Hyatt Place Hyderabad Banjara Hills",
            "description": "Modern select-service hotel in Banjara Hills with 24/7 dining and spacious rooms.",
            "location": "Hyderabad",
            "price_per_night": 120.0,
            "amenities": ["Pool", "Fitness Center", "24/7 Cafe", "Free WiFi", "Lounge"],
            "image_url": "https://images.unsplash.com/photo-1587985064135-0366536eab42?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4170, "lng": 78.4459}
        },
        {
            "name": "Fortune Park Vallabha",
            "description": "A comfortable business hotel in Gachibowli with modern amenities and easy IT park access.",
            "location": "Hyderabad",
            "price_per_night": 110.0,
            "amenities": ["Restaurant", "Gym", "Free WiFi", "Meeting Rooms", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1568084680786-a84f91d1153c?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4415, "lng": 78.3489}
        },
        {
            "name": "Hotel Green Park",
            "description": "Established hotel in Begumpet offering reliable hospitality and convenient location near airport.",
            "location": "Hyderabad",
            "price_per_night": 115.0,
            "amenities": ["Pool", "Restaurant", "Gym", "Bar", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1578683010236-d716f9a3f461?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4434, "lng": 78.4679}
        },
        
        # Budget-Friendly Hotels
        {
            "name": "FabHotel Prime Cyber Towers",
            "description": "Budget-friendly hotel in Hitech City with clean rooms and essential amenities for business travelers.",
            "location": "Hyderabad",
            "price_per_night": 70.0,
            "amenities": ["Free WiFi", "AC", "TV", "Restaurant", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4462, "lng": 78.3797}
        },
        {
            "name": "OYO Townhouse Banjara Hills",
            "description": "Affordable accommodation in upscale Banjara Hills neighborhood with modern amenities.",
            "location": "Hyderabad",
            "price_per_night": 65.0,
            "amenities": ["Free WiFi", "AC", "TV", "Cafe", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1566195992011-5f6b21e539aa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4206, "lng": 78.4502}
        },
        {
            "name": "Treebo Trend Alankrita",
            "description": "Value hotel in Gachibowli offering comfortable stays for IT professionals and budget travelers.",
            "location": "Hyderabad",
            "price_per_night": 75.0,
            "amenities": ["Free WiFi", "AC", "Restaurant", "TV", "Laundry"],
            "image_url": "https://images.unsplash.com/photo-1522771739844-6a9f6d5f14af?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4390, "lng": 78.3515}
        },
        {
            "name": "Hotel Sitara Grand",
            "description": "Economical option near Secunderabad Railway Station with basic amenities and good connectivity.",
            "location": "Hyderabad",
            "price_per_night": 55.0,
            "amenities": ["Restaurant", "AC", "Free WiFi", "Parking", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4399, "lng": 78.5015}
        },
        {
            "name": "Hotel Sohum Heritage",
            "description": "Budget hotel near HITEC City metro station, ideal for business travelers on a budget.",
            "location": "Hyderabad",
            "price_per_night": 60.0,
            "amenities": ["Restaurant", "Free WiFi", "AC", "TV", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1625244724120-1fd1d34d00f6?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4498, "lng": 78.3830}
        },
        
        # Boutique & Specialty Hotels
        {
            "name": "Taj Deccan",
            "description": "Elegant heritage property in Banjara Hills blending traditional charm with modern comforts.",
            "location": "Hyderabad",
            "price_per_night": 140.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Garden", "Heritage Architecture"],
            "image_url": "https://images.unsplash.com/photo-1580977276076-ae4b8c219b8c?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4144, "lng": 78.4520}
        },
        {
            "name": "Marigold By Green Park",
            "description": "Boutique business hotel in Begumpet with personalized service and contemporary design.",
            "location": "Hyderabad",
            "price_per_night": 105.0,
            "amenities": ["Restaurant", "Gym", "Free WiFi", "Business Center", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1618773928121-c32242e63f39?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4456, "lng": 78.4665}
        },
        {
            "name": "Hotel Golkonda",
            "description": "Classic hotel in Masab Tank offering traditional hospitality with modern upgrades.",
            "location": "Hyderabad",
            "price_per_night": 95.0,
            "amenities": ["Restaurant", "Bar", "Free WiFi", "Parking", "Banquet Halls"],
            "image_url": "https://images.unsplash.com/photo-1629140727571-9b5c6f6267b4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4017, "lng": 78.4654}
        }
    ]

    print(f"Adding {len(hotels_data)} Hyderabad hotels...")

    for hotel_data in hotels_data:
        hotel = Hotel(
            name=hotel_data["name"],
            description=hotel_data["description"],
            location=hotel_data["location"],
            price_per_night=hotel_data["price_per_night"],
            amenities=hotel_data["amenities"],
            image_url=hotel_data["image_url"],
            location_coords=hotel_data.get("location_coords"),
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        # Upsert into database based on name
        result = await db.hotels.update_one(
            {"name": hotel.name},
            {"$set": hotel.dict(by_alias=True, exclude={"id", "_id"})},
            upsert=True
        )
        
        if result.upserted_id:
            print(f"Added hotel: {hotel.name} (ID: {result.upserted_id})")
        else:
            print(f"Updated hotel: {hotel.name}")

    print("Done!")

if __name__ == "__main__":
    asyncio.run(add_hyderabad_hotels())
