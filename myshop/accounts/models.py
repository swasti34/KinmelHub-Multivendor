from django.db import models
from django.contrib.auth.models import AbstractUser
from django.conf import settings
# Create your models here.

from django.contrib.auth.models import AbstractUser
from django.db import models
from geopy.geocoders import Nominatim

from django.contrib.auth.models import AbstractUser
from django.conf import settings
from geopy.geocoders import Nominatim
from django.db import models

class CustomUser(AbstractUser):
    address = models.TextField(blank=True, null=True)
    phone = models.CharField(max_length=20, blank=True, null=True)

    latitude = models.FloatField(blank=True, null=True)
    longitude = models.FloatField(blank=True, null=True)

    def save(self, *args, **kwargs):
        # Automatically fetch latitude and longitude when address is provided
        if self.address and (not self.latitude or not self.longitude):
            geolocator = Nominatim(user_agent="myapp")
            location = geolocator.geocode(self.address)
            if location:
                self.latitude = location.latitude
                self.longitude = location.longitude
        super().save(*args, **kwargs)

    def __str__(self):
        return self.username

class ProfileData(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, related_name="profile", on_delete=models.CASCADE)
    profile_picture = models.ImageField(upload_to="profile_picture", blank=True, null=True)
    address = models.TextField(blank=True, null=True)  # ✅ Keep this for form usage
    bio = models.TextField(blank=True, null=True)
    dob = models.DateField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username}'s profile"



from django.db import models
from django.conf import settings
from geopy.geocoders import Nominatim

class SellerProfile(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='sellerprofile')
    shopname = models.CharField(max_length=100)
    phone = models.CharField(max_length=20)
    address = models.TextField()
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)

    def save(self, *args, **kwargs):
        # Automatically geocode shop address
        if self.address and (not self.latitude or not self.longitude):
            from geopy.geocoders import Nominatim
            geolocator = Nominatim(user_agent="accounts")
            location = geolocator.geocode(self.address)
            if location:
                self.latitude = location.latitude
                self.longitude = location.longitude
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.shopname} ({self.user.username})"



