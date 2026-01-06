# from django.urls import path
# from . import views 

# urlpatterns = [
#     path("", views.home, name="home"),
#     path("<int:flight_id>", views.flight, name="flight"),
#     path("<int:flight_id>/book", views.book, name="book"),
#     # path("add/", views.add_flight,  name="add_flight")
# ]


from django.urls import path
from . import views

urlpatterns = [
    # Landing and search
    path('', views.index, name='index'),
    path('search/', views.home, name='home'),
    path('search/results/', views.search_flights, name='search_flights'),
    
    # Flight details and booking
    path('flight/<int:flight_id>/', views.flight_detail, name='flight_detail'),
    path('flight/<int:flight_id>/confirm/', views.confirm_booking, name='confirm_booking'),
    path('flight/<int:flight_id>/book/', views.book_flight, name='book_flight'),
    path('booking/<int:booking_id>/success/', views.booking_success, name='booking_success'),
    
    # User bookings
    path('my-bookings/', views.booking_history, name='booking_history'),
    path('booking/<int:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
    
    # Alerts and notifications
    path('alerts/', views.flight_alerts, name='flight_alerts'),
    
    # Support chatbot
    path('support/', views.chatbot, name='chatbot'),
    
    # Analytics dashboard
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # AJAX endpoints
    # path('api/airport-search/', views.search_airports, name='airport_search'),
    path("search-airports/", views.search_airports, name="search_airports"),
]