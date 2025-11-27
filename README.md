# 🌾 Smart Agriculture - Climate Monitoring System

An automated web-based system for monitoring climate parameters to help farmers make data-driven decisions for efficient agricultural management.

## 🎯 Features

- **Real-time Climate Monitoring**: Track temperature, humidity, soil moisture, rainfall, and air quality
- **Interactive Dashboard**: Beautiful, responsive dashboard with live charts and statistics
- **Smart Alerts**: Automated alerts when climate conditions exceed safe thresholds
- **Historical Analysis**: View and analyze historical climate data trends
- **User Authentication**: Secure login system with farmer profiles
- **Admin Panel**: Comprehensive admin interface for data management
- **API Integration**: Support for OpenWeatherMap API or simulated data
- **Mobile Responsive**: Works perfectly on desktop, tablet, and mobile devices

## 🛠️ Technology Stack

- **Backend**: Django 5.2.6 (Python)
- **Frontend**: HTML5, CSS3, JavaScript, Bootstrap 5
- **Database**: SQLite (development), PostgreSQL (production)
- **Charts**: Chart.js
- **Icons**: Font Awesome 6
- **Fonts**: Google Fonts (Poppins)

## 📦 Installation

### Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

### Setup Instructions

1. **Clone or Download the Project**
   ```bash
   # If you have the project files, navigate to the project directory
   cd smart_agro
   ```

2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run Database Migrations**
   ```bash
   python manage.py migrate
   ```

4. **Create Superuser (Optional)**
   ```bash
   python manage.py createsuperuser
   ```
   - Username: admin
   - Password: admin123

5. **Collect Sample Data**
   ```bash
   # Generate simulated weather data
   python manage.py collect_weather_data --simulate
   
   # Or use real API data (requires OpenWeatherMap API key)
   python manage.py collect_weather_data --api-key YOUR_API_KEY
   ```

6. **Start the Development Server**
   ```bash
   python manage.py runserver
   ```

7. **Access the Application**
   - Open your browser and go to: `http://127.0.0.1:8000`
   - Admin panel: `http://127.0.0.1:8000/admin`

## 🚀 Usage

### For Farmers

1. **Register an Account**
   - Click "Register" on the homepage
   - Fill in your farm details
   - Create your account

2. **View Dashboard**
   - Monitor real-time climate data
   - Check alerts and notifications
   - View historical trends

3. **Add Manual Data**
   - Click "Add Data" to manually enter climate readings
   - Useful for testing or when sensors are offline

4. **View History**
   - Access historical data with filtering options
   - Export data for analysis

### For Administrators

1. **Admin Panel Access**
   - Go to `/admin`
   - Login with superuser credentials
   - Manage all system data

2. **Data Management**
   - View and edit climate data
   - Manage user accounts
   - Handle alerts and notifications

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# OpenWeatherMap API (optional)
OPENWEATHER_API_KEY=your_api_key_here

# Database (for production)
DATABASE_URL=postgresql://user:password@localhost:5432/smart_agro

# Security
SECRET_KEY=your_secret_key_here
DEBUG=False
```

### API Integration

To use real weather data instead of simulated data:

1. Get an API key from [OpenWeatherMap](https://openweathermap.org/api)
2. Set the API key in your environment or pass it as a parameter:
   ```bash
   python manage.py collect_weather_data --api-key YOUR_API_KEY
   ```

### Scheduled Data Collection

Set up automated data collection using cron jobs:

```bash
# Add to crontab (runs every 30 minutes)
*/30 * * * * cd /path/to/smart_agro && python manage.py collect_weather_data --simulate
```

## 📊 Data Models

### ClimateData
- `temperature`: Temperature in Celsius
- `humidity`: Humidity percentage
- `rainfall`: Rainfall in mm
- `soil_moisture`: Soil moisture percentage
- `air_quality`: Air quality level (Excellent, Good, Moderate, Poor, Very Poor)
- `light_intensity`: Light intensity in lux
- `wind_speed`: Wind speed in km/h
- `pressure`: Atmospheric pressure in hPa
- `timestamp`: Data collection timestamp
- `location`: Farm location

### Alert
- `alert_type`: Type of alert (temperature, humidity, soil_moisture, etc.)
- `severity`: Alert severity (low, medium, high, critical)
- `message`: Alert message
- `is_active`: Whether alert is active
- `created_at`: Alert creation timestamp

### UserProfile
- `user`: Associated Django user
- `farm_name`: Name of the farm
- `location`: Farm location
- `phone`: Contact phone number
- `is_farmer`: Whether user is a farmer

## 🎨 Customization

### Styling
- Edit `climate_monitoring/static/climate_monitoring/css/style.css`
- Modify color schemes, fonts, and layouts
- Add custom animations and effects

### Templates
- Customize HTML templates in `climate_monitoring/templates/`
- Add new pages and features
- Modify existing layouts

### JavaScript
- Enhance functionality in `climate_monitoring/static/climate_monitoring/js/main.js`
- Add new interactive features
- Integrate additional APIs

## 🔒 Security Features

- User authentication and authorization
- CSRF protection
- SQL injection prevention
- XSS protection
- Secure password handling
- Admin panel security

## 📱 Mobile Support

The application is fully responsive and works on:
- Desktop computers
- Tablets
- Mobile phones
- Various screen sizes

## 🚀 Deployment

### Production Setup

1. **Database**: Use PostgreSQL for production
2. **Static Files**: Configure static file serving
3. **Environment**: Set `DEBUG=False`
4. **Security**: Use environment variables for secrets
5. **Web Server**: Use Gunicorn or similar
6. **Reverse Proxy**: Use Nginx or Apache

### Heroku Deployment

1. Create `Procfile`:
   ```
   web: gunicorn smart_agro.wsgi
   ```

2. Add to `requirements.txt`:
   ```
   gunicorn==21.2.0
   psycopg2-binary==2.9.9
   ```

3. Deploy to Heroku

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🆘 Support

For support and questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## 🔮 Future Enhancements

- IoT sensor integration
- Machine learning predictions
- Mobile app development
- Advanced analytics
- Multi-farm support
- Weather forecasting
- Crop recommendation system

---

**Built with ❤️ for Smart Agriculture**

*Helping farmers make data-driven decisions for better crop yields and sustainable farming practices.*
