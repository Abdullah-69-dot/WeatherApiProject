# 🌤️ Django Weather Dashboard

A modern, premium weather dashboard built with Django and OpenWeatherMap API. Features automatic location detection, glassmorphism UI design, and real-time weather data.

![Weather Dashboard](https://images.unsplash.com/photo-1592210454132-328629aff92d?auto=format&fit=crop&w=1000&q=80)

## ✨ Features

- **📍 Automatic Location Detection**: Detects user's location via Geolocation API.
- **🔍 Manual City Search**: Fallback search for any city worldwide.
- **🎨 Premium UI Design**:
  - Glassmorphism effects
  - Dynamic gradient backgrounds based on weather
  - Smooth CSS animations
  - Responsive design (Mobile & Desktop)
- **⚡ Real-time Data**: Fetches current temperature, humidity, wind speed, and "feels like" temp.
- **🛡️ Robust Error Handling**: Handles network errors, invalid API keys, and missing locations gracefully.

## 🛠️ Prerequisites

Before you begin, ensure you have:
- **Python 3.8+** installed.
- An **OpenWeatherMap API Key** (Free). [Get it here](https://home.openweathermap.org/api_keys).

## 🚀 Installation & Setup

Follow these steps to get the project running in minutes:

### 1. Clone the Repository
```bash
git clone <repository-url>
cd weather_dashboard
```

### 2. Create a Virtual Environment
It's recommended to use a virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment Variables
1. Create a `.env` file in the project root (next to `manage.py`).
2. Add your OpenWeatherMap API Key and other settings:

```env
OPENWEATHER_API_KEY=your_api_key_here
SECRET_KEY=django-insecure-your-secret-key
DEBUG=True
```

> **Note**: Ensure there are no spaces around the `=` sign and no quotes around the values.

### 5. Run Migrations
Initialize the database (SQLite):
```bash
python manage.py migrate
```

### 6. Run the Server
Start the development server:
```bash
python manage.py runserver
```

### 7. Access the Dashboard
Open your browser and visit:
[http://localhost:8000](http://localhost:8000)

## 🧪 Running Tests

The project includes comprehensive unit tests. To run them:
```bash
python manage.py test weather.tests
```

## 📂 Project Structure

```
weather_dashboard/
├── weather/                 # Main App
│   ├── views.py            # API & View Logic
│   ├── utils.py            # Weather API Integration
│   ├── urls.py             # App Routing
│   └── tests.py            # Unit Tests
├── weather_dashboard/       # Project Settings
│   ├── settings.py         # Configuration
│   └── urls.py             # Main Routing
├── static/                  # Static Assets
│   ├── css/style.css       # Premium Styles
│   └── js/dashboard.js     # Frontend Logic
├── templates/               # HTML Templates
│   └── weather/
│       └── dashboard.html  # Main Dashboard
├── .env                     # Environment Variables (Not committed)
├── manage.py               # Django CLI
└── requirements.txt        # Python Dependencies
```

## 🔧 Troubleshooting

### "API key not configured" Error
- Ensure you created the `.env` file in the root directory.
- Ensure `OPENWEATHER_API_KEY` is spelled correctly.
- Restart the server after creating or modifying `.env`.

### "Invalid API key" Error
- Check if your API key is correct on [OpenWeatherMap](https://home.openweathermap.org/api_keys).
- **Wait 10-30 minutes** after generating a new key for it to activate.

### "Location not found"
- Ensure you allowed location access in your browser.
- If using manual search, check the spelling of the city name.

## 📝 License

This project is open source and available under the [MIT License](LICENSE).

---
*Built with ❤️ using Django & Vanilla JS*
