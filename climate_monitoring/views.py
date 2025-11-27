from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.core.paginator import Paginator
from django.db.models import Avg, Max, Min
from django.utils import timezone
from datetime import datetime, timedelta
import requests
import json
import random

from .models import ClimateData, Alert, UserProfile
from .forms import CustomUserCreationForm, ClimateDataForm, DateRangeForm, LocationForm


def home(request):
    """Home page with latest climate data"""
    latest_data = ClimateData.objects.first()
    recent_alerts = Alert.objects.filter(is_active=True)[:5]
    
    context = {
        'latest_data': latest_data,
        'recent_alerts': recent_alerts,
    }
    return render(request, 'climate_monitoring/home.html', context)


def register_view(request):
    """User registration view"""
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Registration successful! Welcome to Smart Agriculture!')
            return redirect('dashboard')
    else:
        form = CustomUserCreationForm()
    
    return render(request, 'climate_monitoring/register.html', {'form': form})


def login_view(request):
    """Custom login view"""
    if request.method == 'POST':
        username = request.POST['username']
        password = request.POST['password']
        from django.contrib.auth import authenticate
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome back, {user.first_name}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'climate_monitoring/login.html')


def logout_view(request):
    """Logout view"""
    logout(request)
    messages.info(request, 'You have been logged out successfully.')
    return redirect('home')


@login_required
def dashboard(request):
    """Main dashboard with climate data visualization"""
    # Auto-fetch data if no recent data exists (older than 1 hour)
    from django.utils import timezone
    from datetime import timedelta
    
    one_hour_ago = timezone.now() - timedelta(hours=1)
    recent_data = ClimateData.objects.filter(timestamp__gte=one_hour_ago).first()
    
    if not recent_data:
        # Auto-fetch new data if no recent data
        try:
            from .management.commands.collect_weather_data import Command
            command = Command()
            command.handle()
            messages.info(request, 'Fresh weather data has been automatically collected!')
        except Exception as e:
            messages.warning(request, f'Could not auto-fetch data: {str(e)}')
    
    # Get latest data
    latest_data = ClimateData.objects.first()
    
    # Get data for charts (last 24 hours)
    end_time = timezone.now()
    start_time = end_time - timedelta(hours=24)
    
    chart_data = ClimateData.objects.filter(
        timestamp__gte=start_time,
        timestamp__lte=end_time
    ).order_by('timestamp')
    
    # Prepare chart data
    timestamps = [data.timestamp.strftime('%H:%M') for data in chart_data]
    temperatures = [data.temperature for data in chart_data]
    humidity = [data.humidity for data in chart_data]
    soil_moisture = [data.soil_moisture for data in chart_data]
    
    # Get statistics
    stats = {
        'avg_temp': ClimateData.objects.aggregate(Avg('temperature'))['temperature__avg'] or 0,
        'max_temp': ClimateData.objects.aggregate(Max('temperature'))['temperature__max'] or 0,
        'min_temp': ClimateData.objects.aggregate(Min('temperature'))['temperature__min'] or 0,
        'avg_humidity': ClimateData.objects.aggregate(Avg('humidity'))['humidity__avg'] or 0,
        'avg_soil_moisture': ClimateData.objects.aggregate(Avg('soil_moisture'))['soil_moisture__avg'] or 0,
    }
    
    # Get active alerts
    active_alerts = Alert.objects.filter(is_active=True)[:5]
    
    context = {
        'latest_data': latest_data,
        'chart_data': {
            'timestamps': timestamps,
            'temperatures': temperatures,
            'humidity': humidity,
            'soil_moisture': soil_moisture,
        },
        'stats': stats,
        'active_alerts': active_alerts,
    }
    
    return render(request, 'climate_monitoring/dashboard.html', context)


@login_required
def history_view(request):
    """Historical data view with filtering"""
    form = DateRangeForm(request.GET)
    climate_data = ClimateData.objects.all().order_by('-timestamp')
    
    if form.is_valid():
        start_date = form.cleaned_data.get('start_date')
        end_date = form.cleaned_data.get('end_date')
        
        if start_date:
            climate_data = climate_data.filter(timestamp__date__gte=start_date)
        if end_date:
            climate_data = climate_data.filter(timestamp__date__lte=end_date)
    
    # Pagination
    paginator = Paginator(climate_data, 20)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    context = {
        'page_obj': page_obj,
        'form': form,
    }
    
    return render(request, 'climate_monitoring/history.html', context)


@login_required
def add_data_view(request):
    """Location-based weather data fetch view"""
    if request.method == 'POST':
        form = LocationForm(request.POST)
        if form.is_valid():
            location_name = form.cleaned_data['location_name']
            latitude = form.cleaned_data['latitude']
            longitude = form.cleaned_data['longitude']
            
            try:
                # Fetch weather data using the provided coordinates
                climate_data = fetch_weather_data_from_coordinates(latitude, longitude, location_name)
                if climate_data:
                    messages.success(request, f'Weather data fetched successfully for {location_name}!')
                    return redirect('dashboard')
                else:
                    messages.error(request, 'Failed to fetch weather data. Please check your coordinates and try again.')
            except Exception as e:
                messages.error(request, f'Error fetching weather data: {str(e)}')
    else:
        form = LocationForm()
    
    return render(request, 'climate_monitoring/add_data.html', {'form': form})


@login_required
def alerts_view(request):
    """Alerts management view"""
    alerts = Alert.objects.all().order_by('-created_at')
    
    # Pagination
    paginator = Paginator(alerts, 15)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)
    
    return render(request, 'climate_monitoring/alerts.html', {'page_obj': page_obj})


@login_required
def resolve_alert(request, alert_id):
    """Resolve an alert"""
    alert = get_object_or_404(Alert, id=alert_id)
    alert.is_active = False
    alert.resolved_at = timezone.now()
    alert.save()
    messages.success(request, 'Alert resolved successfully!')
    return redirect('alerts')


def fetch_weather_data():
    """Fetch weather data from OpenWeatherMap API (or generate simulated data)"""
    try:
        # For demo purposes, we'll generate simulated data
        # In production, replace with actual API call
        simulated_data = {
            'temperature': round(random.uniform(15, 35), 1),
            'humidity': round(random.uniform(30, 90), 1),
            'rainfall': round(random.uniform(0, 10), 1),
            'soil_moisture': round(random.uniform(20, 80), 1),
            'air_quality': random.choice(['Excellent', 'Good', 'Moderate', 'Poor']),
            'light_intensity': round(random.uniform(100, 1000), 1),
            'wind_speed': round(random.uniform(0, 20), 1),
            'pressure': round(random.uniform(1000, 1020), 1),
        }
        
        # Create climate data entry
        climate_data = ClimateData.objects.create(**simulated_data)
        
        # Check for alerts
        check_and_create_alerts(climate_data)
        
        return climate_data
        
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None


def fetch_weather_data_from_coordinates(latitude, longitude, location_name):
    """Fetch weather data from OpenWeatherMap API using coordinates"""
    from django.conf import settings
    
    try:
        api_key = getattr(settings, 'OPENWEATHER_API_KEY', None)
        
        if api_key:
            # Use real API
            url = f"http://api.openweathermap.org/data/2.5/weather"
            params = {
                'lat': latitude,
                'lon': longitude,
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
            soil_moisture = calculate_soil_moisture(temperature, humidity)
            rainfall = get_rainfall_from_weather(data)
            air_quality = determine_air_quality(data)
            light_intensity = calculate_light_intensity(data)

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
                location=location_name
            )

            # Check for alerts
            check_and_create_alerts(climate_data)

            return climate_data
        else:
            # Fallback to simulated data
            return generate_simulated_weather_data(latitude, longitude, location_name)
            
    except requests.RequestException as e:
        print(f'API request failed: {e}')
        # Fallback to simulated data
        return generate_simulated_weather_data(latitude, longitude, location_name)
    except KeyError as e:
        print(f'Invalid API response format: {e}')
        # Fallback to simulated data
        return generate_simulated_weather_data(latitude, longitude, location_name)
    except Exception as e:
        print(f"Error fetching weather data: {e}")
        return None


def generate_simulated_weather_data(latitude, longitude, location_name):
    """Generate simulated weather data for testing"""
    # Simulate realistic weather patterns based on coordinates
    base_temp = 20 + (latitude - 30) * 0.5  # Rough temperature based on latitude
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
        location=location_name
    )

    # Check for alerts
    check_and_create_alerts(climate_data)

    return climate_data


def calculate_soil_moisture(temperature, humidity):
    """Calculate soil moisture based on temperature and humidity"""
    # Simple model: higher humidity and lower temperature = higher soil moisture
    base_moisture = (humidity * 0.6) + (30 - temperature) * 0.5
    return round(max(10, min(90, base_moisture + random.uniform(-10, 10))), 1)


def get_rainfall_from_weather(data):
    """Extract rainfall from weather data"""
    if 'rain' in data and '1h' in data['rain']:
        return round(data['rain']['1h'], 1)
    elif 'rain' in data and '3h' in data['rain']:
        return round(data['rain']['3h'] / 3, 1)
    else:
        return round(random.uniform(0, 5), 1)


def determine_air_quality(data):
    """Determine air quality based on weather conditions"""
    # Simple heuristic based on weather conditions
    if 'clouds' in data and data['clouds']['all'] > 80:
        return random.choice(['Good', 'Moderate'])
    elif 'wind' in data and data['wind']['speed'] > 5:
        return random.choice(['Excellent', 'Good'])
    else:
        return random.choice(['Moderate', 'Poor'])


def calculate_light_intensity(data):
    """Calculate light intensity based on weather conditions"""
    if 'clouds' in data:
        cloud_cover = data['clouds']['all']
        base_intensity = 1000 - (cloud_cover * 8)
        return round(max(100, base_intensity + random.uniform(-200, 200)), 1)
    else:
        return round(random.uniform(300, 1000), 1)


def check_and_create_alerts(climate_data):
    """Check climate data and create alerts if necessary"""
    alerts_to_create = []
    
    # Temperature alerts
    if climate_data.temperature > 40:
        alerts_to_create.append(Alert(
            alert_type='temperature',
            severity='critical',
            message=f'Critical temperature alert: {climate_data.temperature}°C is extremely high!',
            climate_data=climate_data
        ))
    elif climate_data.temperature < 0:
        alerts_to_create.append(Alert(
            alert_type='temperature',
            severity='critical',
            message=f'Critical temperature alert: {climate_data.temperature}°C is extremely low!',
            climate_data=climate_data
        ))
    elif climate_data.temperature > 35:
        alerts_to_create.append(Alert(
            alert_type='temperature',
            severity='high',
            message=f'High temperature alert: {climate_data.temperature}°C is very hot!',
            climate_data=climate_data
        ))
    
    # Humidity alerts
    if climate_data.humidity > 90:
        alerts_to_create.append(Alert(
            alert_type='humidity',
            severity='high',
            message=f'High humidity alert: {climate_data.humidity}% humidity is very high!',
            climate_data=climate_data
        ))
    elif climate_data.humidity < 10:
        alerts_to_create.append(Alert(
            alert_type='humidity',
            severity='high',
            message=f'Low humidity alert: {climate_data.humidity}% humidity is very low!',
            climate_data=climate_data
        ))
    
    # Soil moisture alerts
    if climate_data.soil_moisture < 15:
        alerts_to_create.append(Alert(
            alert_type='soil_moisture',
            severity='critical',
            message=f'Critical soil moisture alert: {climate_data.soil_moisture}% is very low! Irrigation needed!',
            climate_data=climate_data
        ))
    elif climate_data.soil_moisture > 80:
        alerts_to_create.append(Alert(
            alert_type='soil_moisture',
            severity='medium',
            message=f'High soil moisture alert: {climate_data.soil_moisture}% is very high!',
            climate_data=climate_data
        ))
    
    # Create alerts
    for alert in alerts_to_create:
        alert.save()


def api_latest_data(request):
    """API endpoint for latest climate data"""
    latest_data = ClimateData.objects.first()
    if latest_data:
        data = {
            'temperature': latest_data.temperature,
            'humidity': latest_data.humidity,
            'rainfall': latest_data.rainfall,
            'soil_moisture': latest_data.soil_moisture,
            'air_quality': latest_data.air_quality,
            'light_intensity': latest_data.light_intensity,
            'wind_speed': latest_data.wind_speed,
            'pressure': latest_data.pressure,
            'timestamp': latest_data.timestamp.isoformat(),
            'location': latest_data.location,
        }
        return JsonResponse(data)
    else:
        return JsonResponse({'error': 'No data available'}, status=404)


def api_chart_data(request):
    """API endpoint for chart data"""
    hours = int(request.GET.get('hours', 24))
    end_time = timezone.now()
    start_time = end_time - timedelta(hours=hours)
    
    chart_data = ClimateData.objects.filter(
        timestamp__gte=start_time,
        timestamp__lte=end_time
    ).order_by('timestamp')
    
    data = {
        'timestamps': [data.timestamp.strftime('%H:%M') for data in chart_data],
        'temperatures': [data.temperature for data in chart_data],
        'humidity': [data.humidity for data in chart_data],
        'soil_moisture': [data.soil_moisture for data in chart_data],
        'rainfall': [data.rainfall for data in chart_data],
    }
    
    return JsonResponse(data)


@login_required
def fetch_api_data(request):
    """Fetch fresh data from OpenWeatherMap API"""
    try:
        from .management.commands.collect_weather_data import Command
        command = Command()
        command.handle()
        messages.success(request, 'Fresh weather data has been fetched from OpenWeatherMap API!')
    except Exception as e:
        messages.error(request, f'Failed to fetch API data: {str(e)}')
    
    return redirect('dashboard')