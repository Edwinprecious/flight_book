from django.http import HttpResponse, HttpResponseRedirect, JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.urls import reverse
from django.contrib.auth.decorators import login_required
from django.db.models import Q, Count
from django.utils import timezone
from datetime import datetime, timedelta
from .models import Flight, Airport, Booking, UserProfile, FlightAlert, ChatMessage, Passenger
from django.core.paginator import Paginator


def index(request):
    """Landing page"""
    return render(request, 'flights/index.html')


def home(request):
    """Flight search page"""
    return render(request, 'flights/home.html')

def search_flights(request):
    # If it's a new search, save filters in session
    if 'departure' in request.GET or 'arrival' in request.GET:
        request.session['filters'] = {
            'departure': request.GET.get('departure', '').strip(),
            'arrival': request.GET.get('arrival', '').strip(),
            'departing': request.GET.get('departing', ''),
            'passengers': request.GET.get('passengers', '1'),
            'travel_class': request.GET.get('class', 'economy'),
        }

    filters = request.session.get('filters', {})

    flights = Flight.objects.filter(status='scheduled')

    if filters.get('departure'):
        flights = flights.filter(
            Q(origin__city__icontains=filters['departure']) |
            Q(origin__code__icontains=filters['departure'])
        )

    if filters.get('arrival'):
        flights = flights.filter(
            Q(destination__city__icontains=filters['arrival']) |
            Q(destination__code__icontains=filters['arrival'])
        )

    if filters.get('departing'):
        try:
            dep_date = datetime.strptime(filters['departing'], '%Y-%m-%d').date()
            flights = flights.filter(departure_time__date=dep_date)
        except ValueError:
            pass

    # Seat availability
    passengers = int(filters.get('passengers', 1))
    travel_class = filters.get('travel_class', 'economy')
    if travel_class == 'economy':
        flights = flights.filter(economy_seats__gte=passengers)
    elif travel_class == 'business':
        flights = flights.filter(business_seats__gte=passengers)
    elif travel_class == 'first':
        flights = flights.filter(first_seats__gte=passengers)

    # Alternative flights if none found
    alternative_flights = []
    if not flights.exists():
        alternative_flights = Flight.objects.filter(status='scheduled')

    # 🔑 Paginate alternative flights (5 per page)
    paginator = Paginator(alternative_flights, 5)
    page_number = request.GET.get('page')
    alternative_flights = paginator.get_page(page_number)

    context = {
        'flights': flights,
        'alternative_flights': alternative_flights,
        'query': filters,  # still pass filters for display
    }
    return render(request, 'flights/search_results.html', context)


# def search_flights(request):
#     """Search for flights with filters"""
#     departure = request.GET.get('departure', '').strip()
#     arrival = request.GET.get('arrival', '').strip()
#     departing = request.GET.get('departing', '')
#     # departure = request.GET.get('departure', '')
#     returning = request.GET.get('returning', '')
#     passengers = request.GET.get('passengers', '1')
#     travel_class = request.GET.get('class', 'economy')
#     trip_type = request.GET.get('trip_type', 'return')
    
#     # Start with all future flights
#     flights = Flight.objects.filter(
#         origin__city__icontains=departure,
#         destination__city__icontains=arrival,
#         # departure_time__date=departing,
#         # departure_time__gte=timezone.now(),
#         status='scheduled'
#     )
    
#     # Filter by departure city/code
#     if departure:
#         flights = flights.filter(
#             Q(origin__city__icontains=departure) | Q(origin__code__icontains=departure)
#         )
    
#     # Filter by arrival city/code
#     if arrival:
#         flights = flights.filter(
#             Q(destination__city__icontains=arrival) | Q(destination__code__icontains=arrival)
#         )
    
#     # Filter by departure date
#     dep_date = None
#     if departing:
#         try:
#             dep_date = datetime.strptime(departing, '%Y-%m-%d').date()
#             flights = flights.filter(departure_time__date=dep_date)
#         except ValueError:
#             pass
    
#     # Check seat availability for the class
#     if travel_class == 'economy':
#         flights = flights.filter(economy_seats__gte=int(passengers))
#     elif travel_class == 'business':
#         flights = flights.filter(business_seats__gte=int(passengers))
#     elif travel_class == 'first':
#         flights = flights.filter(first_seats__gte=int(passengers))



#       # Alternative flights if none found
    
#     alternative_flights = []
#     if not flights.exists():
#         alternative_flights = Flight.objects.filter(status='scheduled')

#          # Paginate alternative flights (10 per page)
#         paginator = Paginator(alternative_flights, 5)
#         page_number = request.GET.get('page')
#         alternative_flights = paginator.get_page(page_number)
    
#     context = {
#         'flights': flights,
#         'alternative_flights': alternative_flights,
#         'query': {
#             'departure': departure,
#             'arrival': arrival,
#             'departing': departing,
#             'returning': returning,
#             'passengers': passengers,
#             'travel_class': travel_class,
#             'trip_type': trip_type,
#         }
#     }
    
#     return render(request, 'flights/search_results.html', context)


# def search_airports(request):
#     """AJAX endpoint for airport autocomplete - returns HTML for HTMX"""
#     query = request.GET.get('q', '').strip()
    
#     if len(query) < 1:
#         return HttpResponse('')  # Return empty for HTMX
    
#     airports = Airport.objects.filter(
#         Q(city__icontains=query) | Q(code__icontains=query)
#     )[:10]
    
#     if not airports:
#         return HttpResponse('<div class="no-results">No airports found</div>')
    
#     # Generate HTML response
#     html = ''
#     for airport in airports:
#         # Determine which input this is for
#         input_id = 'departure' if 'departure' in request.headers.get('HX-Target', '') else 'arrival'
#         html += f'''
#         <div class="autocomplete-item" onclick="selectAirport('{input_id}', '{airport.city} ({airport.code})')">
#             <span class="airport-city">{airport.city}</span>
#             <span class="airport-code">({airport.code})</span>
#         </div>
#         '''
    
#     return HttpResponse(html)





# def search_airports(request):
#     arrival_q = request.GET.get('arrival', '').strip()
#     depature_q = request.GET.get('departure', '').strip()
#     field = arrival_q or depature_q
#     # field = request.GET.get('field', '')  # 'departure' or 'arrival'

#     if not field:
#         return HttpResponse('')

#     # airports = Airport.objects.filter(
#     #     Q(city__icontains=arrival_q) | Q(code__icontains=query)
#     # )[:10]

#     airports = Airport.objects.filter(
#         Q(city__icontains=field) | Q(code__icontains=field)
#     )

#     return render(request, "flights/partials/airport_results.html", {
#         "results": airports,
#         "field": field
#     })

# v2
def search_airports(request):
    query = request.GET.get('q', '').strip()
    
    if not query:
        return HttpResponse('')

    airports = Airport.objects.filter(
        Q(city__icontains=query) | Q(code__icontains=query)
    )[:10]  # Limit results for performance

    # Get the field from the request to know which input triggered this
    field = request.GET.get('field', '')

    return render(request, "flights/partials/airport_results.html", {
        "results": airports,
        "field": field
    })


def flight_detail(request, flight_id):
    """View individual flight details"""
    flight = get_object_or_404(Flight, id=flight_id)
    passengers = request.GET.get('passengers', 1)
    travel_class = request.GET.get('class', 'economy')
    
    context = {
        'flight': flight,
        'passengers': passengers,
        'travel_class': travel_class,
        'price': flight.get_price(travel_class),
        'available_seats': flight.get_available_seats(travel_class),
    }
    
    return render(request, 'flights/flight_detail.html', context)


@login_required
def confirm_booking(request, flight_id):
    """Confirm booking details before payment"""
    flight = get_object_or_404(Flight, id=flight_id)
    passengers = int(request.GET.get('passengers', 1))
    travel_class = request.GET.get('class', 'economy')
    
    price_per_person = flight.get_price(travel_class)
    total_price = price_per_person * passengers
    
    context = {
        'flight': flight,
        'passengers': passengers,
        'travel_class': travel_class,
        'price_per_person': price_per_person,
        'total_price': total_price,
    }
    
    return render(request, 'flights/confirm.html', context)


@login_required
def book_flight(request, flight_id):
    """Create booking (simplified - no payment integration yet)"""
    if request.method != 'POST':
        return redirect('confirm_booking', flight_id=flight_id)
    
    flight = get_object_or_404(Flight, id=flight_id)
    passengers = int(request.POST.get('passengers', 1))
    travel_class = request.POST.get('travel_class', 'economy')
    
    # Check seat availability
    available_seats = flight.get_available_seats(travel_class)
    if available_seats < passengers:
        return render(request, 'flights/confirm.html', {
            'flight': flight,
            'error': 'Not enough seats available',
        })
    
    # Calculate price
    price_per_person = flight.get_price(travel_class)
    total_price = price_per_person * passengers
    
    # Create booking
    booking = Booking.objects.create(
        user=request.user,
        flight=flight,
        passenger_count=passengers,
        travel_class=travel_class,
        total_price=total_price,
        status='confirmed'
    )
    
    # Deduct seats
    if travel_class == 'economy':
        flight.economy_seats -= passengers
    elif travel_class == 'business':
        flight.business_seats -= passengers
    elif travel_class == 'first':
        flight.first_seats -= passengers
    flight.save()
    
    # Add miles to user profile
    profile, created = UserProfile.objects.get_or_create(user=request.user)
    profile.add_miles(booking.miles_earned)
    
    return redirect('booking_success', booking_id=booking.id)


@login_required
def booking_success(request, booking_id):
    """Booking confirmation page"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    return render(request, 'flights/booking_success.html', {'booking': booking})


@login_required
def booking_history(request):
    """View user's booking history"""
    bookings = Booking.objects.filter(user=request.user).select_related('flight', 'flight__origin', 'flight__destination')
    
    # Separate upcoming and past bookings
    upcoming = bookings.filter(flight__departure_time__gte=timezone.now())
    past = bookings.filter(flight__departure_time__lt=timezone.now())
    
    context = {
        'upcoming_bookings': upcoming,
        'past_bookings': past,
    }
    
    return render(request, 'flights/booking_history.html', context)


@login_required
def cancel_booking(request, booking_id):
    """Cancel a booking"""
    booking = get_object_or_404(Booking, id=booking_id, user=request.user)
    
    if booking.status == 'confirmed':
        booking.status = 'cancelled'
        booking.save()
        
        # Return seats to flight
        flight = booking.flight
        if booking.travel_class == 'economy':
            flight.economy_seats += booking.passenger_count
        elif booking.travel_class == 'business':
            flight.business_seats += booking.passenger_count
        elif booking.travel_class == 'first':
            flight.first_seats += booking.passenger_count
        flight.save()
    
    return redirect('booking_history')


@login_required
def flight_alerts(request):
    """View flight delay alerts for user's bookings"""
    user_flights = Flight.objects.filter(
        bookings__user=request.user,
        bookings__status='confirmed'
    ).distinct()
    
    alerts = FlightAlert.objects.filter(flight__in=user_flights).order_by('-created_at')
    
    return render(request, 'flights/alerts.html', {'alerts': alerts})


@login_required
def chatbot(request):
    """Support chatbot interface"""
    if request.method == 'POST':
        message = request.POST.get('message', '').strip()
        
        if message:
            # Save user message
            user_msg = ChatMessage.objects.create(
                user=request.user,
                message=message,
                is_bot_response=False
            )
            
            # Generate bot response (simple keyword matching for now)
            bot_response = generate_bot_response(message)
            
            # Save bot response
            ChatMessage.objects.create(
                user=request.user,
                message=bot_response,
                is_bot_response=True
            )
            
            if request.headers.get('HX-Request'):
                # Return just the new messages for HTMX
                messages = ChatMessage.objects.filter(user=request.user).order_by('created_at')
                return render(request, 'flights/partials/chat_messages.html', {'messages': messages})
    
    # Get chat history
    messages = ChatMessage.objects.filter(user=request.user).order_by('created_at')
    
    return render(request, 'flights/chatbot.html', {'messages': messages})


def generate_bot_response(message):
    """Simple chatbot response generator"""
    message_lower = message.lower()
    
    # Keywords for common queries
    if 'book' in message_lower or 'booking' in message_lower:
        return "To book a flight, use our flight search page. Enter your departure and arrival cities, dates, and number of passengers. I can help you with specific questions about the booking process!"
    
    elif 'cancel' in message_lower:
        return "You can cancel your booking from the 'My Bookings' page. Click on the booking you want to cancel and select 'Cancel Booking'. Refund policies vary by fare type."
    
    elif 'baggage' in message_lower or 'luggage' in message_lower:
        return "Economy class passengers get 1 checked bag (23kg). Business class gets 2 bags (32kg each). First class gets 3 bags (32kg each). Carry-on is 7kg for all classes."
    
    elif 'check-in' in message_lower or 'check in' in message_lower:
        return "Online check-in opens 24 hours before departure. You can check in via our website or mobile app. Airport check-in opens 3 hours before international flights."
    
    elif 'delay' in message_lower or 'delayed' in message_lower:
        return "Flight delay information is available on the 'Flight Alerts' page. You'll receive notifications if your flight is delayed. For current status, check your booking details."
    
    elif 'miles' in message_lower or 'rewards' in message_lower:
        return "You earn miles on every flight! Economy earns 100 miles per hour of flight, Business earns 150, First earns 200. View your miles balance in your profile."
    
    elif 'contact' in message_lower or 'help' in message_lower:
        return "For urgent assistance, call our 24/7 hotline at 1-800-FLIGHTS. You can also email support@flightbooker.com. I'm here to answer common questions!"
    
    else:
        return "I'm here to help! You can ask me about booking flights, cancellations, baggage allowance, check-in, flight delays, rewards miles, or how to contact support."

@login_required
def dashboard(request):
    """Analytics dashboard for user"""
    user = request.user
    
    # Get user stats
    total_bookings = Booking.objects.filter(user=user).count()
    completed_trips = Booking.objects.filter(user=user, status='completed').count()
    upcoming_trips = Booking.objects.filter(
        user=user,
        status='confirmed',
        flight__departure_time__gte=timezone.now()
    ).count()
    
    # Get profile for miles
    profile, created = UserProfile.objects.get_or_create(user=user)

    miles_needed = max(0, 10000 - profile.total_miles)
    
    # Recent bookings
    recent_bookings = Booking.objects.filter(user=user).order_by('-booked_at')[:5]
    
    # Calculate total spent
    total_spent = sum(b.total_price for b in Booking.objects.filter(user=user))
    
    context = {
        'total_bookings': total_bookings,
        'completed_trips': completed_trips,
        'upcoming_trips': upcoming_trips,
        'total_miles': profile.total_miles,
        'total_spent': total_spent,
        'recent_bookings': recent_bookings,
    }
    
    return render(request, 'flights/dashboard.html', context)