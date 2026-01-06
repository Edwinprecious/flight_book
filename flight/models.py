from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import datetime, timedelta

class Airport(models.Model):
    code = models.CharField(max_length=3, unique=True)
    city = models.CharField(max_length=64)
    country = models.CharField(max_length=64, default='Unknown')
    
    def __str__(self):
        return f"{self.city} ({self.code})"
    
    class Meta:
        ordering = ['city']


    """
    the meaning of related_name in this context is that when you are linking back you are linking back to Airport as departures

    and this is one To many relationship
    """

class Flight(models.Model):
    FLIGHT_STATUS = [
        ('scheduled', 'Scheduled'),
        ('delayed', 'Delayed'),
        ('cancelled', 'Cancelled'),
        ('departed', 'Departed'),
        ('arrived', 'Arrived'),
    ]
    
    flight_number = models.CharField(max_length=10)
    origin = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='departures')
    destination = models.ForeignKey(Airport, on_delete=models.CASCADE, related_name='arrivals')
    departure_time = models.DateTimeField()
    duration = models.IntegerField(help_text="Duration in minutes")
    arrival_time = models.DateTimeField()
    
    # Pricing per class
    economy_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    business_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    first_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Seats available per class
    economy_seats = models.IntegerField(default=150)
    business_seats = models.IntegerField(default=30)
    first_seats = models.IntegerField(default=10)
    
    status = models.CharField(max_length=20, choices=FLIGHT_STATUS, default='scheduled')
    airline = models.CharField(max_length=64, default='Emirates')
    
    # created_at = models.DateTimeField(default=timezone.now)
    from django.utils import timezone
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.flight_number}: {self.origin.code} → {self.destination.code} ({self.departure_time.strftime('%Y-%m-%d %H:%M')})"
    
    def get_price(self, travel_class):
        """Get price for specific class"""
        prices = {
            'economy': self.economy_price,
            'business': self.business_price,
            'first': self.first_price,
        }
        return prices.get(travel_class, self.economy_price)
    
    def get_available_seats(self, travel_class):
        """Get available seats for specific class"""
        seats = {
            'economy': self.economy_seats,
            'business': self.business_seats,
            'first': self.first_seats,
        }
        return seats.get(travel_class, 0)
    
    def is_delayed(self):
        """Check if flight is delayed"""
        return self.status == 'delayed'
    
    class Meta:
        ordering = ['departure_time']


class UserProfile(models.Model):
    """Extended user profile for flight bookings"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True)
    passport_number = models.CharField(max_length=20, blank=True)
    date_of_birth = models.DateField(null=True, blank=True)
    frequent_flyer_number = models.CharField(max_length=20, blank=True)
    total_miles = models.IntegerField(default=0)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
    
    def add_miles(self, miles):
        """Add miles to user's account"""
        self.total_miles += miles
        self.save()


class Booking(models.Model):
    BOOKING_STATUS = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('cancelled', 'Cancelled'),
        ('completed', 'Completed'),
    ]
    
    booking_reference = models.CharField(max_length=10, unique=True)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='bookings')
    
    # Passenger details
    passenger_count = models.IntegerField(default=1)
    travel_class = models.CharField(max_length=20, default='economy')
    
    # Pricing
    total_price = models.DecimalField(max_digits=10, decimal_places=2)
    miles_earned = models.IntegerField(default=0)
    
    # Status
    status = models.CharField(max_length=20, choices=BOOKING_STATUS, default='pending')
    
    # Timestamps
    booked_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return f"{self.booking_reference} - {self.user.username} - {self.flight.flight_number}"
    
    def calculate_miles(self):
        """Calculate miles based on flight distance and class"""
        base_miles = self.flight.duration // 60 * 100  # Rough calculation
        multiplier = {'economy': 1, 'business': 1.5, 'first': 2}.get(self.travel_class, 1)
        return int(base_miles * multiplier * self.passenger_count)
    
    def generate_reference(self):
        """Generate unique booking reference"""
        import random
        import string
        return ''.join(random.choices(string.ascii_uppercase + string.digits, k=8))
    
    def save(self, *args, **kwargs):
        if not self.booking_reference:
            self.booking_reference = self.generate_reference()
        if not self.miles_earned:
            self.miles_earned = self.calculate_miles()
        super().save(*args, **kwargs)
    
    class Meta:
        ordering = ['-booked_at']


class Passenger(models.Model):
    """Individual passenger details for a booking"""
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='passengers')
    first_name = models.CharField(max_length=64)
    last_name = models.CharField(max_length=64)
    passport_number = models.CharField(max_length=20)
    date_of_birth = models.DateField(auto_now_add=True)
    seat_number = models.CharField(max_length=5, blank=True)
    
    def __str__(self):
        return f"{self.first_name} {self.last_name} - {self.booking.booking_reference}"


class FlightAlert(models.Model):
    """Alerts for flight delays/cancellations"""
    ALERT_TYPE = [
        ('delay', 'Flight Delayed'),
        ('cancellation', 'Flight Cancelled'),
        ('gate_change', 'Gate Changed'),
        ('time_change', 'Time Changed'),
    ]
    
    flight = models.ForeignKey(Flight, on_delete=models.CASCADE, related_name='alerts')
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPE)
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)
    is_sent = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.alert_type} - {self.flight.flight_number}"
    
    def notify_passengers(self):
        """Notify all passengers with bookings on this flight"""
        bookings = self.flight.bookings.filter(status='confirmed')
        # Here you would implement email/SMS notification
        self.is_sent = True
        self.save()
        return bookings.count()
    
    class Meta:
        ordering = ['-created_at']


class ChatMessage(models.Model):
    """Support chatbot messages"""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='chat_messages')
    message = models.TextField()
    response = models.TextField(blank=True)
    is_bot_response = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.created_at.strftime('%Y-%m-%d %H:%M')}"
    
    class Meta:
        ordering = ['created_at']