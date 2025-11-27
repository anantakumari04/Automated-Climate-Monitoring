"""
Django management command to collect weather data from OpenWeatherMap API
or generate simulated data for testing purposes.
"""

import os
import random
import requests
from django.core.management.base import BaseCommand
from django.conf import settings
from climate_monitoring.models import ClimateData, Alert
from climate_monitoring.views import check_and_create_alerts


class Command(BaseCommand):
    help = 'Collect weather data from API or generate simulated data'

    def add_arguments(self, parser):
        parser.add_argument(
            '--api-key',
            type=str,
            help='OpenWeatherMap API key (if not provided, will use simulated data)',
        )
        parser.add_argument(
            '--lat',
            type=float,
            default=28.6139,
            help='Latitude for weather data (default: Delhi)',
        )
        parser.add_argument(
            '--lon',
            type=float,
            default=77.2090,
            help='Longitude for weather data (default: Delhi)',
        )
        parser.add_argument(
            '--simulate',
            action='store_true',
            help='Force simulation mode even if API key is provided',
        )

    def handle(self, *args, **options):
        from django.conf import settings
        
        api_key = (options.get('api_key') or 
                  os.getenv('OPENWEATHER_API_KEY') or 
                  getattr(settings, 'OPENWEATHER_API_KEY', None))
        lat = options.get('lat') or getattr(settings, 'DEFAULT_LATITUDE', 28.6139)
        lon = options.get('lon') or getattr(settings, 'DEFAULT_LONGITUDE', 77.2090)
        simulate = options.get('simulate')

        if api_key and not simulate:
            self.stdout.write('Fetching data from OpenWeatherMap API...')
            climate_data = self.fetch_weather_from_api(api_key, lat, lon)
        else:
            self.stdout.write('Generating simulated weather data...')
            climate_data = self.generate_simulated_data()

        if climate_data:
            self.stdout.write(
                self.style.SUCCESS(
                    f'Successfully collected weather data: '
                    f'Temp: {climate_data.temperature}°C, '
                    f'Humidity: {climate_data.humidity}%, '
                    f'Soil: {climate_data.soil_moisture}%'
                )
            )
        else:
            self.stdout.write(
                self.style.ERROR('Failed to collect weather data')
            )

    def fetch_weather_from_api(self, api_key, lat, lon):
        """Fetch weather data from OpenWeatherMap API"""
        try:
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            response.raise_for_status()
            data = response.json()

            # Extract weather data
            temperature = data['main']['temp']
            humidity = data['main']['humidity']
            pressure = data['main']['pressure']
            wind_speed = data['wind']['speed'] * 3.6  # Convert m/s to km/h
            
            # Generate additional agricultural parameters
            soil_moisture = self.calculate_soil_moisture(temperature, humidity)
            rainfall = self.get_rainfall_from_weather(data)
            air_quality = self.determine_air_quality(data)
            light_intensity = self.calculate_light_intensity(data)

            # Create climate data entry
            climate_data = ClimateData.objects.create(
                temperature=temperature,
                humidity=humidity,
                rainfall=rainfall,
                soil_moisture=soil_moisture,
                air_quality=air_quality,
                light_intensity=light_intensity,
                wind_speed=wind_speed,
                pressure=pressure,
                location=f"Farm Location ({lat}, {lon})"
            )

            # Check for alerts
            check_and_create_alerts(climate_data)

            return climate_data

        except requests.RequestException as e:
            self.stdout.write(
                self.style.ERROR(f'API request failed: {e}')
            )
            return None
        except KeyError as e:
            self.stdout.write(
                self.style.ERROR(f'Invalid API response format: {e}')
            )
            return None

    def generate_simulated_data(self):
        """Generate simulated weather data for testing"""
        # Simulate realistic weather patterns
        base_temp = random.uniform(20, 30)
        temperature = round(base_temp + random.uniform(-5, 5), 1)
        
        humidity = round(random.uniform(40, 80), 1)
        rainfall = round(random.uniform(0, 15), 1)
        soil_moisture = round(random.uniform(30, 70), 1)
        
        air_quality_options = ['Excellent', 'Good', 'Moderate', 'Poor', 'Very Poor']
        air_quality = random.choice(air_quality_options)
        
        light_intensity = round(random.uniform(200, 1000), 1)
        wind_speed = round(random.uniform(0, 25), 1)
        pressure = round(random.uniform(1000, 1020), 1)

        # Create climate data entry
        climate_data = ClimateData.objects.create(
            temperature=temperature,
            humidity=humidity,
            rainfall=rainfall,
            soil_moisture=soil_moisture,
            air_quality=air_quality,
            light_intensity=light_intensity,
            wind_speed=wind_speed,
            pressure=pressure,
            location="Simulated Farm Location"
        )

        # Check for alerts
        check_and_create_alerts(climate_data)

        return climate_data

    def calculate_soil_moisture(self, temperature, humidity):
        """Calculate soil moisture based on temperature and humidity"""
        # Simple model: higher humidity and lower temperature = higher soil moisture
        base_moisture = (humidity * 0.6) + (30 - temperature) * 0.5
        return round(max(10, min(90, base_moisture + random.uniform(-10, 10))), 1)

    def get_rainfall_from_weather(self, data):
        """Extract rainfall from weather data"""
        if 'rain' in data and '1h' in data['rain']:
            return round(data['rain']['1h'], 1)
        elif 'rain' in data and '3h' in data['rain']:
            return round(data['rain']['3h'] / 3, 1)
        else:
            return round(random.uniform(0, 5), 1)

    def determine_air_quality(self, data):
        """Determine air quality based on weather conditions"""
        # Simple heuristic based on weather conditions
        if 'clouds' in data and data['clouds']['all'] > 80:
            return random.choice(['Good', 'Moderate'])
        elif 'wind' in data and data['wind']['speed'] > 5:
            return random.choice(['Excellent', 'Good'])
        else:
            return random.choice(['Moderate', 'Poor'])

    def calculate_light_intensity(self, data):
        """Calculate light intensity based on weather conditions"""
        if 'clouds' in data:
            cloud_cover = data['clouds']['all']
            base_intensity = 1000 - (cloud_cover * 8)
            return round(max(100, base_intensity + random.uniform(-200, 200)), 1)
        else:
            return round(random.uniform(300, 1000), 1)
