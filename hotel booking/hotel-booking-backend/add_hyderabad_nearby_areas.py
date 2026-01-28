import asyncio
from app.db.client import db
from app.models.hotel import Hotel
from datetime import datetime

async def add_hyderabad_nearby_areas():
    """Add hotels in Hyderabad suburbs, outskirts, and nearby areas"""
    hotels_data = [
        # ==================== SHAMSHABAD (Airport Area) ====================
        {
            "name": "Courtyard by Marriott Hyderabad",
            "description": "Modern hotel near Rajiv Gandhi International Airport with contemporary design and excellent connectivity.",
            "location": "Hyderabad",
            "price_per_night": 135.0,
            "amenities": ["Airport Shuttle", "Pool", "Restaurant", "Gym", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.2403, "lng": 78.4294}
        },
        {
            "name": "Holiday Inn Express Hyderabad Airport",
            "description": "Convenient airport hotel in Shamshabad with complimentary breakfast and shuttle service.",
            "location": "Hyderabad",
            "price_per_night": 85.0,
            "amenities": ["Airport Shuttle", "Free Breakfast", "Gym", "Free WiFi", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.2350, "lng": 78.4250}
        },
        
        # ==================== KOMPALLY (North Hyderabad) ====================
        {
            "name": "Vivanta Hyderabad Begumpet",
            "description": "Upscale hotel in Kompally with rooftop dining and modern amenities.",
            "location": "Hyderabad",
            "price_per_night": 145.0,
            "amenities": ["Rooftop Restaurant", "Pool", "Spa", "Gym", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.5355, "lng": 78.4914}
        },
        {
            "name": "FabExpress Kompally",
            "description": "Budget hotel in Kompally area with clean rooms and basic amenities.",
            "location": "Hyderabad",
            "price_per_night": 55.0,
            "amenities": ["Free WiFi", "AC", "TV", "Parking", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.5445, "lng": 78.4895}
        },
        
        # ==================== UPPAL (East Hyderabad) ====================
        {
            "name": "Haritha Hotel Uppal",
            "description": "Government-run hotel in Uppal with lake views and comfortable accommodations.",
            "location": "Hyderabad",
            "price_per_night": 75.0,
            "amenities": ["Lake View", "Restaurant", "Garden", "Free WiFi", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4065, "lng": 78.5593}
        },
        {
            "name": "Hotel Deccan Serai Uppal",
            "description": "Mid-range hotel near Uppal Metro with business facilities and dining.",
            "location": "Hyderabad",
            "price_per_night": 90.0,
            "amenities": ["Restaurant", "Gym", "Free WiFi", "Meeting Rooms", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1571896349842-68c894913d3e?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4089, "lng": 78.5565}
        },
        
        # ==================== KUKATPALLY (Northwest Hyderabad) ====================
        {
            "name": "GreenPark Hyderabad Kukatpally",
            "description": "Business hotel in Kukatpally with modern amenities and easy metro access.",
            "location": "Hyderabad",
            "price_per_night": 100.0,
            "amenities": ["Pool", "Restaurant", "Gym", "Bar", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4948, "lng": 78.3984}
        },
        {
            "name": "Hotel Sohum Kukatpally",
            "description": "Comfortable budget hotel near KPHB with good connectivity to IT hubs.",
            "location": "Hyderabad",
            "price_per_night": 65.0,
            "amenities": ["Restaurant", "Free WiFi", "AC", "Parking", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4923, "lng": 78.3912}
        },
        
        # ==================== L.B. NAGAR (South Hyderabad) ====================
        {
            "name": "FabHotel Prime LB Nagar",
            "description": "Budget business hotel in LB Nagar with proximity to metro and ring road.",
            "location": "Hyderabad",
            "price_per_night": 60.0,
            "amenities": ["Free WiFi", "AC", "TV", "Restaurant", "Parking"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.3456, "lng": 78.5522}
        },
        {
            "name": "Hotel Meridian LB Nagar",
            "description": "Mid-range hotel in LB Nagar with conference facilities and dining options.",
            "location": "Hyderabad",
            "price_per_night": 80.0,
            "amenities": ["Restaurant", "Meeting Rooms", "Gym", "Free WiFi", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.3489, "lng": 78.5498}
        },
        
        # ==================== SECUNDERABAD AREA ====================
        {
            "name": "Hotel Minerva Grand Secunderabad",
            "description": "Established hotel near Secunderabad Railway Station with rooftop restaurant.",
            "location": "Hyderabad",
            "price_per_night": 95.0,
            "amenities": ["Rooftop Restaurant", "Bar", "Gym", "Free WiFi", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1571896349842-68c894913d3e?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4399, "lng": 78.5015}
        },
        {
            "name": "The Golkonda Hotel Secunderabad",
            "description": "Heritage-style hotel in Secunderabad with traditional hospitality and modern comfort.",
            "location": "Hyderabad",
            "price_per_night": 110.0,
            "amenities": ["Pool", "Restaurant", "Bar", "Gym", "Heritage Decor"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4435, "lng": 78.4983}
        },
        
        # ==================== MIYAPUR (West Hyderabad) ====================
        {
            "name": "Lemon Tree Hotel Miyapur",
            "description": "Fresh and vibrant hotel in Miyapur with easy access to Metro and Hitech City.",
            "location": "Hyderabad",
            "price_per_night": 95.0,
            "amenities": ["Restaurant", "Gym", "Bar", "Free WiFi", "Colorful Design"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4952, "lng": 78.3584}
        },
        {
            "name": "Hotel Grand Miyapur",
            "description": "Budget hotel near Miyapur Metro with comfortable rooms and good connectivity.",
            "location": "Hyderabad",
            "price_per_night": 60.0,
            "amenities": ["Restaurant", "Free WiFi", "AC", "Parking", "Metro Access"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4968, "lng": 78.3612}
        },
        
        # ==================== KONDAPUR (IT Corridor) ====================
        {
            "name": "Fairfield by Marriott Hyderabad",
            "description": "Modern business hotel in Kondapur with rooftop pool and multiple dining options.",
            "location": "Hyderabad",
            "price_per_night": 125.0,
            "amenities": ["Rooftop Pool", "Restaurant", "Gym", "Business Center", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4615, "lng": 78.3648}
        },
        {
            "name": "Treebo Trend Kondapur",
            "description": "Value hotel in Kondapur IT area with modern amenities and comfortable stays.",
            "location": "Hyderabad",
            "price_per_night": 70.0,
            "amenities": ["Free WiFi", "AC", "Restaurant", "TV", "Laundry"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4652, "lng": 78.3689}
        },
        
        # ==================== MADHAPUR (Hitech City Extended) ====================
        {
            "name": "Oakwood Residence Kapil Hyderabad",
            "description": "Serviced apartments in Madhapur offering extended stay facilities and home-like comfort.",
            "location": "Hyderabad",
            "price_per_night": 140.0,
            "amenities": ["Kitchenette", "Pool", "Gym", "Laundry", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1566073771259-6a8506099945?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4485, "lng": 78.3915}
        },
        {
            "name": "Lemon Tree Premier Madhapur",
            "description": "Upscale Lemon Tree property in Madhapur with modern design and excellent service.",
            "location": "Hyderabad",
            "price_per_night": 115.0,
            "amenities": ["Pool", "Restaurant", "Gym", "Bar", "Free WiFi"],
            "image_url": "https://images.unsplash.com/photo-1551882547-ff40c63fe5fa?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4456, "lng": 78.3912}
        },
        
        # ==================== JUBILEE HILLS EXTENSION ====================
        {
            "name": "Olive Hotel Jubilee Hills",
            "description": "Boutique hotel in Jubilee Hills with personalized service and elegant rooms.",
            "location": "Hyderabad",
            "price_per_night": 130.0,
            "amenities": ["Restaurant", "Bar", "Gym", "Free WiFi", "Boutique Design"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4326, "lng": 78.4089}
        },
        
        # ==================== PATANCHERU (Suburban Industrial Area) ====================
        {
            "name": "Hotel Haritha Patancheru",
            "description": "Budget hotel in Patancheru industrial area with basic amenities and good value.",
            "location": "Hyderabad",
            "price_per_night": 55.0,
            "amenities": ["Restaurant", "Free WiFi", "AC", "Parking", "Room Service"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.5333, "lng": 78.2644}
        },
        
        # ==================== NANAKRAMGUDA (Financial District) ====================
        {
            "name": "Westin Hyderabad Mindspace Financial District",
            "description": "Luxury hotel in the Financial District with stunning city views and premium amenities.",
            "location": "Hyderabad",
            "price_per_night": 210.0,
            "amenities": ["Pool", "Spa", "Fine Dining", "City View", "Business Center"],
            "image_url": "https://images.unsplash.com/photo-1582719478250-c89cae4dc85b?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4210, "lng": 78.3393}
        },
        {
            "name": "Hotel Sitara Grand Financial District",
            "description": "Mid-range option in Nanakramguda near IT parks and commercial hubs.",
            "location": "Hyderabad",
            "price_per_night": 85.0,
            "amenities": ["Restaurant", "Free WiFi", "Gym", "Business Center", "Bar"],
            "image_url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4198, "lng": 78.3412}
        },
        
        # ==================== AMEERPET (Central Location) ====================
        {
            "name": "Hotel Grand Kakatiya Ameerpet",
            "description": "Central hotel in Ameerpet with easy metro access and multiple dining options.",
            "location": "Hyderabad",
            "price_per_night": 90.0,
            "amenities": ["Restaurant", "Bar", "Gym", "Free WiFi", "Metro Access"],
            "image_url": "https://images.unsplash.com/photo-1571896349842-68c894913d3e?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4375, "lng": 78.4482}
        },
        
        # ==================== LINGAMPALLY (West Suburb) ====================
        {
            "name": "Hotel Apple Park Lingampally",
            "description": "Budget hotel near Lingampally Railway Station with basic comforts.",
            "location": "Hyderabad",
            "price_per_night": 50.0,
            "amenities": ["Restaurant", "AC", "Free WiFi", "Parking", "Railway Proximity"],
            "image_url": "https://images.unsplash.com/photo-1555854877-bab0e564b8d5?auto=format&fit=crop&w=800&q=80",
            "location_coords": {"lat": 17.4656, "lng": 78.3245}
        }
    ]

    print(f"Adding {len(hotels_data)} hotels in Hyderabad suburbs and nearby areas...")
    print("\nAreas covered:")
    
    areas = [
        "Shamshabad (Airport Area)",
        "Kompally (North)",
        "Uppal (East)",
        "Kukatpally (Northwest)",
        "LB Nagar (South)",
        "Secunderabad",
        "Miyapur (West)",
        "Kondapur (IT Corridor)",
        "Madhapur (Hitech City)",
        "Jubilee Hills Extension",
        "Patancheru (Industrial)",
        "Nanakramguda (Financial District)",
        "Ameerpet (Central)",
        "Lingampally (West Suburb)"
    ]
    
    for area in areas:
        print(f"  ✓ {area}")
    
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
            print(f"✓ Added: {hotel.name}")
            added_count += 1
        else:
            print(f"○ Updated: {hotel.name}")
            updated_count += 1

    print("\n" + "="*60)
    print(f"✅ Done! Added {added_count} new hotels in Hyderabad suburbs/nearby areas")
    print(f"   Updated {updated_count} existing hotels")
    print("="*60)
    
    # Get total Hyderabad count
    total_hyd = await db.hotels.count_documents({"location": "Hyderabad"})
    print(f"\n📊 Total Hyderabad hotels in database: {total_hyd}")
    print("="*60)

if __name__ == "__main__":
    asyncio.run(add_hyderabad_nearby_areas())
