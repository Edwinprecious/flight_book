from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='user_index'),
    path('register/', views.register, name='register'),
    path('login/', views.login_view, name='login'),
    path('logout/', views.logout_view, name='logout'),
    path('profile/', views.profile, name='profile'),
    path('profile/password/', views.change_password, name='update_password'),
    # path('profile/update/', views.update_profile, name='update_profile'),
    # path('profile/preferences/', views.update_preferences, name='update_preferences'),
]