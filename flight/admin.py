from django.contrib import admin

from .models import Airport, Flight, Booking, Passenger, FlightAlert, ChatMessage, UserProfile


# Register your models here.
# admin.site.register(Airport)
# admin.site.register(Flight)
# admin.site.register(Passenger)
# admin.site.register(UserProfile)
# admin.site.register(ChatMessage)
# admin.site.register(FlightAlert)


@admin.register(Airport)
class AirportAdmin(admin.ModelAdmin):
    list_display = ['code', 'city', 'country']
    search_fields = ['code', 'city', 'country']
    list_filter = ['country']


@admin.register(Flight)
class FlightAdmin(admin.ModelAdmin):
    list_display = ['flight_number', 'origin', 'destination', 'departure_time', 'status', 'available_seats_display']
    list_filter = ['status', 'airline', 'departure_time']
    search_fields = ['flight_number', 'origin__city', 'destination__city']
    date_hierarchy = 'departure_time'
    
    fieldsets = (
        ('Flight Information', {
            'fields': ('flight_number', 'airline', 'origin', 'destination', 'status')
        }),
        ('Schedule', {
            'fields': ('departure_time', 'arrival_time', 'duration')
        }),
        ('Pricing', {
            'fields': ('economy_price', 'business_price', 'first_price')
        }),
        ('Capacity', {
            'fields': ('economy_seats', 'business_seats', 'first_seats')
        }),
    )
    
    def available_seats_display(self, obj):
        total = obj.economy_seats + obj.business_seats + obj.first_seats
        return f"{total} ({obj.economy_seats}E / {obj.business_seats}B / {obj.first_seats}F)"
    available_seats_display.short_description = 'Available Seats'


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ['booking_reference', 'user', 'flight', 'passenger_count', 'travel_class', 'status', 'total_price', 'booked_at']
    list_filter = ['status', 'travel_class', 'booked_at']
    search_fields = ['booking_reference', 'user__username', 'user__email', 'flight__flight_number']
    date_hierarchy = 'booked_at'
    readonly_fields = ['booking_reference', 'booked_at', 'updated_at', 'miles_earned']
    
    fieldsets = (
        ('Booking Details', {
            'fields': ('booking_reference', 'user', 'flight', 'status')
        }),
        ('Passenger Information', {
            'fields': ('passenger_count', 'travel_class')
        }),
        ('Pricing', {
            'fields': ('total_price', 'miles_earned')
        }),
        ('Timestamps', {
            'fields': ('booked_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )


@admin.register(Passenger)
class PassengerAdmin(admin.ModelAdmin):
    list_display = ['full_name', 'booking', 'passport_number', 'seat_number']
    search_fields = ['first_name', 'last_name', 'passport_number', 'booking__booking_reference']
    list_filter = ['booking__flight__departure_time']
    
    def full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"
    full_name.short_description = 'Name'


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'phone', 'frequent_flyer_number', 'total_miles']
    search_fields = ['user__username', 'user__email', 'frequent_flyer_number']
    list_filter = ['total_miles']
    readonly_fields = ['total_miles']


@admin.register(FlightAlert)
class FlightAlertAdmin(admin.ModelAdmin):
    list_display = ['flight', 'alert_type', 'created_at', 'is_sent', 'affected_bookings']
    list_filter = ['alert_type', 'is_sent', 'created_at']
    search_fields = ['flight__flight_number', 'message']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    
    actions = ['send_notifications']
    
    def affected_bookings(self, obj):
        return obj.flight.bookings.filter(status='confirmed').count()
    affected_bookings.short_description = 'Affected Bookings'
    
    def send_notifications(self, request, queryset):
        total_sent = 0
        for alert in queryset:
            if not alert.is_sent:
                count = alert.notify_passengers()
                total_sent += count
        self.message_user(request, f'Sent notifications to {total_sent} passengers.')
    send_notifications.short_description = 'Send notifications to passengers'


@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ['user', 'message_preview', 'is_bot_response', 'created_at']
    list_filter = ['is_bot_response', 'created_at']
    search_fields = ['user__username', 'message', 'response']
    date_hierarchy = 'created_at'
    readonly_fields = ['created_at']
    
    def message_preview(self, obj):
        return obj.message[:50] + '...' if len(obj.message) > 50 else obj.message
    message_preview.short_description = 'Message'


# Customize admin site
admin.site.site_header = 'Flight Booker Administration'
admin.site.site_title = 'Flight Booker Admin'
admin.site.index_title = 'Welcome to Flight Booker Admin Panel'