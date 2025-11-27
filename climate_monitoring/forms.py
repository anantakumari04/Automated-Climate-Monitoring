from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import ClimateData, UserProfile

# CustomUserCreationForm – for user registration
class CustomUserCreationForm(UserCreationForm):
    """Custom user registration form with additional fields"""
    email = forms.EmailField(required=True)
    first_name = forms.CharField(max_length=30, required=True)
    last_name = forms.CharField(max_length=30, required=True)
    farm_name = forms.CharField(max_length=100, required=True)
    location = forms.CharField(max_length=200, required=True)
    phone = forms.CharField(max_length=20, required=True)
    
    class Meta:
        model = User
        fields = ('username', 'first_name', 'last_name', 'email', 'password1', 'password2')
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.first_name = self.cleaned_data['first_name']
        user.last_name = self.cleaned_data['last_name']
        
        if commit:
            user.save()
            # Create user profile
            UserProfile.objects.create(
                user=user,
                farm_name=self.cleaned_data['farm_name'],
                location=self.cleaned_data['location'],
                phone=self.cleaned_data['phone']
            )
        return user

# ClimateDataForm – for manual weather data entry
class ClimateDataForm(forms.ModelForm):
    """Form for manual climate data entry"""
    class Meta:
        model = ClimateData
        fields = [
            'temperature', 'humidity', 'rainfall', 'soil_moisture',
            'air_quality', 'light_intensity', 'wind_speed', 'pressure', 'location'
        ]
        widgets = {
            'temperature': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'humidity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'rainfall': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'soil_moisture': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'air_quality': forms.Select(attrs={'class': 'form-control'}, choices=[
                ('', 'Select Air Quality'),
                ('Excellent', 'Excellent'),
                ('Good', 'Good'),
                ('Moderate', 'Moderate'),
                ('Poor', 'Poor'),
                ('Very Poor', 'Very Poor'),
            ]),
            'light_intensity': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'wind_speed': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'pressure': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'location': forms.TextInput(attrs={'class': 'form-control'}),
        }
# LocationForm – to fetch weather data by coordinates
class LocationForm(forms.Form):
    """Form for entering latitude and longitude to fetch weather data"""
    location_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter farm or location name'
        }),
        label="Location Name"
    )
    latitude = forms.FloatField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.000001',
            'placeholder': 'e.g., 28.6139'
        }),
        label="Latitude",
        help_text="Enter latitude coordinate (e.g., 28.6139 for Delhi)"
    )
    longitude = forms.FloatField(
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'step': '0.000001',
            'placeholder': 'e.g., 77.2090'
        }),
        label="Longitude",
        help_text="Enter longitude coordinate (e.g., 77.2090 for Delhi)"
    )
# DateRangeForm – to filter historical data by date
class DateRangeForm(forms.Form):
    """Form for filtering data by date range"""
    start_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False
    )
    end_date = forms.DateField(
        widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
        required=False
    )
