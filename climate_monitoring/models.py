from django.db import models
from django.contrib.auth.models import User
from django.utils import timezone
import json

# ClimateData – stores weather readings
# Alert – stores warnings (e.g., high temperature, low soil moisture)
# WeatherStation – stores information about weather stations
# UserProfile – stores extra details about users (farmers)

class ClimateData(models.Model):
    """Model to store climate monitoring data"""
    temperature = models.FloatField(help_text="Temperature in Celsius")
    humidity = models.FloatField(help_text="Humidity percentage")
    rainfall = models.FloatField(help_text="Rainfall in mm")
    soil_moisture = models.FloatField(help_text="Soil moisture percentage")
    air_quality = models.CharField(max_length=50, help_text="Air quality level")
    light_intensity = models.FloatField(help_text="Light intensity in lux", default=0)
    wind_speed = models.FloatField(help_text="Wind speed in km/h", default=0)
    pressure = models.FloatField(help_text="Atmospheric pressure in hPa", default=0)
    timestamp = models.DateTimeField(auto_now_add=True)
    location = models.CharField(max_length=100, default="Farm Location")
    
    class Meta:
        ordering = ['-timestamp']
        verbose_name = "Climate Data"
        verbose_name_plural = "Climate Data"
    
    def __str__(self):
        return f"Climate Data ({self.timestamp.strftime('%Y-%m-%d %H:%M')})"
    
    def get_weather_condition(self):
        """Determine weather condition based on data"""
        if self.rainfall > 5:
            return "Rainy"
        elif self.temperature > 35:
            return "Hot"
        elif self.temperature < 10:
            return "Cold"
        elif self.humidity > 80:
            return "Humid"
        else:
            return "Normal"
    
    def is_critical(self):
        """Check if any parameter is in critical range"""
        return (
            self.temperature > 40 or self.temperature < 0 or
            self.humidity > 90 or self.humidity < 10 or
            self.soil_moisture < 15 or self.soil_moisture > 80
        )


class Alert(models.Model):
    """Model to store system alerts"""
    ALERT_TYPES = [
        ('temperature', 'Temperature Alert'),
        ('humidity', 'Humidity Alert'),
        ('soil_moisture', 'Soil Moisture Alert'),
        ('rainfall', 'Rainfall Alert'),
        ('air_quality', 'Air Quality Alert'),
    ]
    
    SEVERITY_LEVELS = [
        ('low', 'Low'),
        ('medium', 'Medium'),
        ('high', 'High'),
        ('critical', 'Critical'),
    ]
    
    alert_type = models.CharField(max_length=20, choices=ALERT_TYPES)
    severity = models.CharField(max_length=10, choices=SEVERITY_LEVELS)
    message = models.TextField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    resolved_at = models.DateTimeField(null=True, blank=True)
    climate_data = models.ForeignKey(ClimateData, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.get_alert_type_display()} - {self.get_severity_display()}"


class WeatherStation(models.Model):
    """Model to store weather station information"""
    name = models.CharField(max_length=100)
    location = models.CharField(max_length=200)
    latitude = models.FloatField()
    longitude = models.FloatField()
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extended user profile for farmers"""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    farm_name = models.CharField(max_length=100, blank=True)
    location = models.CharField(max_length=200, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    is_farmer = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username} - {self.farm_name}"