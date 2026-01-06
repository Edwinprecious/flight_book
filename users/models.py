from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    phone = models.CharField(max_length=20, blank=True, null=True)
    passport_number = models.CharField(max_length=50, blank=True, null=True)

    def __str__(self):
        return f"{self.user.username}'s profile"

class Preferences(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    seat_preference = models.CharField(
        max_length=20,
        choices=[('aisle', 'Aisle'), ('window', 'Window'), ('middle', 'Middle')],
        default='aisle'
    )
    meal_preference = models.CharField(
        max_length=20,
        choices=[('standard', 'Standard'), ('vegetarian', 'Vegetarian'),
                 ('vegan', 'Vegan'), ('halal', 'Halal')],
        default='standard'
    )

    def __str__(self):
        return f"{self.user.username}'s preferences"
