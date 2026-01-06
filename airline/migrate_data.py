"""
Run this script after migrations to populate sample data
Place this in your project root and run: python manage.py shell < migrate_data.py
"""

from flight.models import Airport, Flight
from django.utils import timezone
from datetime import timedelta
import random

print("🚀 Starting data migration...")

# Create Airports
print("\n✈️  Creating airports...")
airports_data = [
    {'code': 'JFK', 'city': 'New York', 'country': 'USA'},
    {'code': 'LAX', 'city': 'Los Angeles', 'country': 'USA'},
    {'code': 'LHR', 'city': 'London', 'country': 'UK'},
    {'code': 'DXB', 'city': 'Dubai', 'country': 'UAE'},
    {'code': 'SIN', 'city': 'Singapore', 'country': 'Singapore'},
    {'code': 'HKG', 'city': 'Hong Kong', 'country': 'Hong Kong'},
    {'code': 'CDG', 'city': 'Paris', 'country': 'France'},
    {'code': 'FRA', 'city': 'Frankfurt', 'country': 'Germany'},
    {'code': 'AMS', 'city': 'Amsterdam', 'country': 'Netherlands'},
    {'code': 'SYD', 'city': 'Sydney', 'country': 'Australia'},
    {'code': 'NRT', 'city': 'Tokyo', 'country': 'Japan'},
    {'code': 'ICN', 'city': 'Seoul', 'country': 'South Korea'},
    {'code': 'BKK', 'city': 'Bangkok', 'country': 'Thailand'},
    {'code': 'IST', 'city': 'Istanbul', 'country': 'Turkey'},
    {'code': 'DOH', 'city': 'Doha', 'country': 'Qatar'},
    {'code': 'LAG', 'city': 'Lagos', 'country': 'Nigeria'},
    {'code': 'ABJ', 'city': 'Abuja', 'country': 'Nigeria'},
]

airports = {}
for data in airports_data:
    airport, created = Airport.objects.get_or_create(
        code=data['code'],
        defaults={'city': data['city'], 'country': data['country']}
    )
    airports[data['code']] = airport
    status = "✅ Created" if created else "⏭️  Exists"
    print(f"  {status}: {airport}")

# Create Flights
print("\n🛫 Creating flights...")
flight_routes = [
    ('JFK', 'LHR', 420, 750, 2200, 4500),  # New York to London
    ('LAX', 'NRT', 660, 800, 2500, 5000),  # LA to Tokyo
    ('DXB', 'SIN', 430, 600, 1800, 3500),  # Dubai to Singapore
    ('LHR', 'DXB', 400, 500, 1500, 3000),  # London to Dubai
    ('JFK', 'LAX', 350, 300, 900, 1800),   # New York to LA
    ('CDG', 'JFK', 480, 650, 1900, 3800),  # Paris to New York
    ('SYD', 'SIN', 480, 550, 1600, 3200),  # Sydney to Singapore
    ('ICN', 'LAX', 720, 900, 2800, 5500),  # Seoul to LA
    ('BKK', 'HKG', 170, 280, 850, 1700),   # Bangkok to Hong Kong
    ('IST', 'LHR', 240, 350, 1000, 2000),  # Istanbul to London
    ('LHR', 'LAG', 240, 350, 1000, 2000),  # london to Nigeria
    ('DXB', 'ABJ', 240, 350, 1000, 2000),  # DUBAI to Nigeria
]

airlines = ['Emirates', 'Singapore Airlines', 'Qatar Airways', 'British Airways', 'Lufthansa']

for idx, (origin_code, dest_code, duration, eco_price, biz_price, first_price) in enumerate(flight_routes, 1):
    # Create flights for next 10 days
    for day in range(10):
        departure = timezone.now() + timedelta(days=day+1, hours=random.randint(6, 20))
        arrival = departure + timedelta(minutes=duration)
        
        flight, created = Flight.objects.get_or_create(
            flight_number=f'EK{idx:03d}',
            departure_time=departure,
            defaults={
                'origin': airports[origin_code],
                'destination': airports[dest_code],
                'arrival_time': arrival,
                'duration': duration,
                'economy_price': eco_price,
                'business_price': biz_price,
                'first_price': first_price,
                'economy_seats': random.randint(100, 180),
                'business_seats': random.randint(20, 40),
                'first_seats': random.randint(8, 15),
                'airline': random.choice(airlines),
                'status': 'scheduled'
            }
        )
        
        if created:
            print(f"  ✅ Created: {flight}")

print("\n✨ Data migration complete!")
print(f"📍 Total airports: {Airport.objects.count()}")
print(f"✈️  Total flights: {Flight.objects.count()}")
print("\n🎉 You're ready to go! Visit /search/ to start booking flights.")