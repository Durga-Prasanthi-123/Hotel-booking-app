import asyncio
from app.db.client import db
from app.models.hotel import Hotel
from datetime import datetime

async def add_nearby_cities_hotels():
    """Add hotels from cities near Hyderabad and other major destinations"""
    hotels_data = [
        # ==================== BANGALORE ====================
        # Luxury Hotels
        {
            "name": "The Leela Palace Bangalore",
            "description": "Opulent palace-inspired hotel with stunning architecture, art collection, and exceptional service.",
            "location": "Bangalore",
            "price_per_night": 280.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Art Gallery", "Butler Service"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 12.9352, "lng": 77.6245}
        },
        {
            "name": "Taj West End Bangalore",
            "description": "Heritage luxury hotel with 20 acres of gardens in the heart of the city.",
            "location": "Bangalore",
            "price_per_night": 240.0,
            "amenities": ["Pool", "Spa", "Garden", "Fine Dining", "Heritage Property"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 12.9698, "lng": 77.5990}
        },
        {
            "name": "ITC Gardenia Bangalore",
            "description": "Eco-friendly luxury hotel with world-class amenities and platinum LEED certification.",
            "location": "Bangalore",
            "price_per_night": 220.0,
            "amenities": ["Pool", "Spa", "Multiple Restaurants", "Eco-Friendly", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 12.9993, "lng": 77.6695}
        },
        
        # Mid-Range Hotels
        {
            "name": "Royal Orchid Hotels Bangalore",
            "description": "Contemporary business hotel near the airport with modern amenities.",
            "location": "Bangalore",
            "price_per_night": 110.0,
            "amenities": ["Pool", "Restaurant", "Gym", "Free WiFi", "Airport Shuttle"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 13.1986, "lng": 77.7066}
        },
        {
            "name": "Lemon Tree Premier Bangalore",
            "description": "Fresh and modern hotel in Electronic City with vibrant design.",
            "location": "Bangalore",
            "price_per_night": 95.0,
            "amenities": ["Restaurant", "Gym", "Bar", "Free WiFi", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1571896349842-68c894913d3e?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 12.8456, "lng": 77.6632}
        },
        
        # Budget Hotels
        {
            "name": "Treebo Trend Brigade Road",
            "description": "Budget-friendly hotel in the shopping district with comfortable rooms.",
            "location": "Bangalore",
            "price_per_night": 60.0,
            "amenities": ["Free WiFi", "AC", "TV", "Restaurant", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 12.9716, "lng": 77.6256}
        },
        
        # ==================== MUMBAI ====================
        {
            "name": "The Taj Mahal Palace Mumbai",
            "description": "Iconic heritage hotel overlooking the Gateway of India, a symbol of Indian hospitality.",
            "location": "Mumbai",
            "price_per_night": 350.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Heritage Property", "Sea View"],
            "image_url": "https://images.unsplash.com/photo-1542314831-068cd1dbfeeb?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.9220, "lng": 72.8332}
        },
        {
            "name": "The St. Regis Mumbai",
            "description": "Ultra-luxury hotel in Lower Parel with butler service and Michelin-star dining.",
            "location": "Mumbai",
            "price_per_night": 320.0,
            "amenities": ["Butler Service", "Spa", "Fine Dining", "Pool", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.9985, "lng": 72.8295}
        },
        {
            "name": "JW Marriott Mumbai Sahar",
            "description": "Modern luxury hotel near the airport with rooftop pool and multiple dining options.",
            "location": "Mumbai",
            "price_per_night": 190.0,
            "amenities": ["Rooftop Pool", "Spa", "Multiple Restaurants", "Gym", "Airport Shuttle"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 19.0896, "lng": 72.8656}
        },
        {
            "name": "Hotel Marine Plaza Mumbai",
            "description": "Art Deco hotel on Marine Drive with stunning sea views and classic charm.",
            "location": "Mumbai",
            "price_per_night": 130.0,
            "amenities": ["Sea View", "Restaurant", "Bar", "Gym", "Rooftop Terrace"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.9432, "lng": 72.8234}
        },
        {
            "name": "FabHotel Bandra West",
            "description": "Budget hotel in trendy Bandra with easy access to restaurants and nightlife.",
            "location": "Mumbai",
            "price_per_night": 70.0,
            "amenities": ["Free WiFi", "AC", "TV", "Restaurant", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 19.0596, "lng": 72.8295}
        },
        
        # ==================== CHENNAI ====================
        {
            "name": "ITC Grand Chola Chennai",
            "description": "Majestic hotel inspired by Chola dynasty architecture with world-class facilities.",
            "location": "Chennai",
            "price_per_night": 260.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "Grand Architecture", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 13.0112, "lng": 80.2209}
        },
        {
            "name": "The Leela Palace Chennai",
            "description": "Beachfront luxury hotel with stunning sea views and elegant accommodations.",
            "location": "Chennai",
            "price_per_night": 240.0,
            "amenities": ["Beach Access", "Pool", "Spa", "Fine Dining", "Sea View"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 12.9889, "lng": 80.2475}
        },
        {
            "name": "Radisson Blu Chennai City Centre",
            "description": "Contemporary hotel in the heart of Chennai with modern amenities and dining.",
            "location": "Chennai",
            "price_per_night": 120.0,
            "amenities": ["Pool", "Restaurant", "Gym", "Bar", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 13.0569, "lng": 80.2425}
        },
        {
            "name": "Hotel Savera Chennai",
            "description": "Well-established hotel in the city center with reliable service and comfort.",
            "location": "Chennai",
            "price_per_night": 85.0,
            "amenities": ["Restaurant", "Gym", "Free WiFi", "Pool", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 13.0601, "lng": 80.2565}
        },
        
        # ==================== PUNE ====================
        {
            "name": "JW Marriott Hotel Pune",
            "description": "Luxury hotel in Senapati Bapat Road with extensive amenities and dining options.",
            "location": "Pune",
            "price_per_night": 180.0,
            "amenities": ["Pool", "Spa", "Multiple Restaurants", "Gym", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.5596, "lng": 73.7802}
        },
        {
            "name": "The Westin Pune Koregaon Park",
            "description": "Modern hotel in trendy Koregaon Park with Heavenly Spa and upscale dining.",
            "location": "Pune",
            "price_per_night": 170.0,
            "amenities": ["Pool", "Spa", "Restaurant", "Gym", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.5362, "lng": 73.8958}
        },
        {
            "name": "Lemon Tree Hotel Pune Hinjewadi",
            "description": "Contemporary hotel in IT hub Hinjewadi with comfortable rooms and cheerful service.",
            "location": "Pune",
            "price_per_night": 90.0,
            "amenities": ["Restaurant", "Gym", "Bar", "Free WiFi", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.5912, "lng": 73.7394}
        },
        {
            "name": "Hotel Sagar Plaza Pune",
            "description": "Budget-friendly hotel near railway station with basic amenities and good connectivity.",
            "location": "Pune",
            "price_per_night": 55.0,
            "amenities": ["Restaurant", "Free WiFi", "AC", "Parking", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 18.5285, "lng": 73.8742}
        },
        
        # ==================== VIJAYAWADA (Very close to Hyderabad) ====================
        {
            "name": "The Gateway Hotel Vijayawada",
            "description": "Upscale hotel on MG Road with modern amenities and Krishna River views.",
            "location": "Vijayawada",
            "price_per_night": 140.0,
            "amenities": ["Pool", "Restaurant", "Gym", "Bar", "River View"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 16.5062, "lng": 80.6480}
        },
        {
            "name": "Hotel Manorama Vijayawada",
            "description": "Mid-range hotel in the city center with comfortable rooms and good dining.",
            "location": "Vijayawada",
            "price_per_night": 75.0,
            "amenities": ["Restaurant", "Free WiFi", "AC", "Gym", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 16.5079, "lng": 80.6466}
        },
        
        # ==================== TIRUPATI (Popular pilgrimage destination) ====================
        {
            "name": "Fortune Select Grand Ridge Tirupati",
            "description": "Premium hotel with views of the Tirumala hills, ideal for pilgrims and tourists.",
            "location": "Tirupati",
            "price_per_night": 125.0,
            "amenities": ["Restaurant", "Gym", "Free WiFi", "Hill View", "Travel Desk"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 13.6288, "lng": 79.4192}
        },
        {
            "name": "Hotel Bliss Tirupati",
            "description": "Budget hotel near the temple with clean rooms and basic amenities.",
            "location": "Tirupati",
            "price_per_night": 50.0,
            "amenities": ["Restaurant", "AC", "Free WiFi", "Parking", "Temple Proximity"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 13.6352, "lng": 79.4192}
        },
        
        # ==================== WARANGAL (Near Hyderabad) ====================
        {
            "name": "Haritha Hotel Warangal",
            "description": "Government-run hotel near Warangal Fort with heritage charm and modern comfort.",
            "location": "Warangal",
            "price_per_night": 80.0,
            "amenities": ["Restaurant", "Garden", "Free WiFi", "Heritage Location", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.9689, "lng": 79.5941}
        },
        {
            "name": "Hotel Ashoka Warangal",
            "description": "Comfortable mid-range hotel in the city center with good amenities.",
            "location": "Warangal",
            "price_per_night": 65.0,
            "amenities": ["Restaurant", "AC", "Free WiFi", "Gym", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.9784, "lng": 79.6004}
        },
        
        # ==================== GOA (Popular tourist destination) ====================
        {
            "name": "Taj Exotica Resort & Spa Goa",
            "description": "Luxurious beachfront resort with Mediterranean architecture and world-class spa.",
            "location": "Goa",
            "price_per_night": 300.0,
            "amenities": ["Beach Access", "Pool", "Spa", "Fine Dining", "Water Sports"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 15.4167, "lng": 73.8347}
        },
        {
            "name": "Alila Diwa Goa",
            "description": "Contemporary resort in South Goa with paddy field views and exceptional service.",
            "location": "Goa",
            "price_per_night": 220.0,
            "amenities": ["Pool", "Spa", "Beach Shuttle", "Multiple Restaurants", "Yoga"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 15.2563, "lng": 73.9509}
        },
        {
            "name": "Lemon Tree Amarante Beach Resort Goa",
            "description": "Vibrant beach resort in Candolim with pools, restaurants, and beach access.",
            "location": "Goa",
            "price_per_night": 130.0,
            "amenities": ["Beach Access", "Pool", "Restaurant", "Bar", "Water Sports"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 15.5180, "lng": 73.7630}
        },
        {
            "name": "Hotel Bougainvillea Goa",
            "description": "Budget beach hotel in Calangute with comfortable rooms and easy beach access.",
            "location": "Goa",
            "price_per_night": 70.0,
            "amenities": ["Beach Access", "Pool", "Restaurant", "Free WiFi", "Garden"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 15.5435, "lng": 73.7554}
        }
    ]

    print(f"Adding {len(hotels_data)} hotels from nearby cities...")
    print("\nCities covered:")
    cities = {}
    for hotel in hotels_data:
        city = hotel["location"]
        cities[city] = cities.get(city, 0) + 1
    
    for city, count in cities.items():
        print(f"  - {city}: {count} hotels")
    
    print("\n" + "="*60)

    added_count = 0
    updated_count = 0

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
            print(f"✓ Added: {hotel.name} ({hotel.location})")
            added_count += 1
        else:
            print(f"○ Updated: {hotel.name} ({hotel.location})")
            updated_count += 1

    print("\n" + "="*60)
    print(f"✅ Done! Added {added_count} new hotels, updated {updated_count} existing hotels")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(add_nearby_cities_hotels())
