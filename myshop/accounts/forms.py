from django import forms
from .models import ProfileData

class ProfileForm(forms.ModelForm):
    class Meta:
        model = ProfileData
        fields = ['profile_picture','bio','dob','address']
        
        widgets={
            'dob':forms.DateInput(attrs={'type':'date'})
        }
from django import forms
from main.models import Product  # ✅ Ensure correct import

class ProductForm(forms.ModelForm):
    class Meta:
        model = Product
        fields = ['name', 'price', 'availability', 'image']
        widgets = {
            'name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter product name'
            }),
            'price': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter price in Rs.'
            }),
            'availability': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter stock % (0–100)',
                'min': 0,
                'max': 100
            }),
            'image': forms.ClearableFileInput(attrs={
                'class': 'form-control'
            }),
        }

from django import forms
from .models import CustomUser
from django.contrib.auth.forms import UserCreationForm
from geopy.geocoders import Nominatim

class RegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    email = forms.EmailField(required=True)
    phone = forms.CharField(max_length=20, required=False)
    address = forms.CharField(max_length=255, required=True)

    class Meta:
        model = CustomUser
        fields = [
            'username',
            'first_name',
            'last_name',
            'email',
            'phone',
            'address',
            'password1',
            'password2',
        ]

    def save(self, commit=True):
        user = super().save(commit=False)
        address = self.cleaned_data.get('address')
        user.address = address

        # Geocode the address
        if address:
            geolocator = Nominatim(user_agent="myapp")
            location = geolocator.geocode(address)
            if location:
                user.latitude = location.latitude
                user.longitude = location.longitude

        if commit:
            user.save()
        return user
