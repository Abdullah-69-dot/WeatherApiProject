"""
Utility functions for fetching weather data from OpenWeatherMap API
"""
import requests
from django.conf import settings


def _fetch_from_openweathermap(params):
    """
    Helper function to fetch data from OpenWeatherMap API
    
    Args:
        params: Dictionary of query parameters
        
    Returns:
        dict: Weather data or error information
    """
    api_key = settings.OPENWEATHER_API_KEY
    
    if not api_key:
        return {
            'success': False,
            'error': 'API key not configured. Please add OPENWEATHER_API_KEY to your .env file.'
        }
    
    # Add common params
    params['appid'] = api_key
    params['units'] = 'metric'
    
    try:
        url = 'https://api.openweathermap.org/data/2.5/weather'
        response = requests.get(url, params=params, timeout=15)
        
        if response.status_code == 401:
            return {
                'success': False,
                'error': 'Invalid API key. Please check your OPENWEATHER_API_KEY in .env file.'
            }
        
        if response.status_code == 404:
            return {
                'success': False,
                'error': 'Location not found. Please check your input.'
            }
        
        response.raise_for_status()
        data = response.json()
        
        return format_weather_data(data)
        
    except requests.exceptions.Timeout:
        return {
            'success': False,
            'error': 'Request timeout. Please try again.'
        }
    except requests.exceptions.ConnectionError:
        return {
            'success': False,
            'error': 'Network error. Please check your internet connection.'
        }
    except requests.exceptions.RequestException as e:
        return {
            'success': False,
            'error': f'Failed to fetch weather data: {str(e)}'
        }
    except Exception as e:
        return {
            'success': False,
            'error': f'Unexpected error: {str(e)}'
        }


def get_weather_by_coords(lat, lon):
    """
    Fetch weather data using latitude and longitude coordinates
    """
    return _fetch_from_openweathermap({
        'lat': lat,
        'lon': lon
    })


def get_weather_by_city(city_name):
    """
    Fetch weather data using city name
    """
    if not city_name or not city_name.strip():
        return {
            'success': False,
            'error': 'City name is required.'
        }
        
    return _fetch_from_openweathermap({
        'q': city_name.strip()
    })


def format_weather_data(data):
    """
    Format raw API response into a clean, frontend-friendly structure
    
    Args:
        data: Raw API response
    
    Returns:
        dict: Formatted weather data
    """
    try:
        return {
            'success': True,
            'location': {
                'name': data.get('name', 'Unknown'),
                'country': data.get('sys', {}).get('country', ''),
                'lat': data.get('coord', {}).get('lat'),
                'lon': data.get('coord', {}).get('lon'),
            },
            'weather': {
                'temperature': round(data.get('main', {}).get('temp', 0), 1),
                'feels_like': round(data.get('main', {}).get('feels_like', 0), 1),
                'humidity': data.get('main', {}).get('humidity', 0),
                'pressure': data.get('main', {}).get('pressure', 0),
                'description': data.get('weather', [{}])[0].get('description', 'Unknown').title(),
                'main': data.get('weather', [{}])[0].get('main', 'Unknown'),
                'icon': data.get('weather', [{}])[0].get('icon', '01d'),
                'wind_speed': round(data.get('wind', {}).get('speed', 0), 1),
                'wind_deg': data.get('wind', {}).get('deg', 0),
                'clouds': data.get('clouds', {}).get('all', 0),
                'visibility': data.get('visibility', 0),
            },
            'timestamp': data.get('dt', 0),
        }
    except Exception as e:
        return {
            'success': False,
            'error': f'Failed to format weather data: {str(e)}'
        }
