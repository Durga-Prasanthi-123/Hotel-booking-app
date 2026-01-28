import requests

try:
    response = requests.get("http://localhost:8000/api/v1/hotels", params={"location": "Hyderabad"})
    response.raise_for_status()
    hotels = response.json()
    print(f"Found {len(hotels)} hotels in Hyderabad:")
    for hotel in hotels:
        print(f"- {hotel['name']} ({hotel['location']})")
except Exception as e:
    print(f"Error: {e}")
