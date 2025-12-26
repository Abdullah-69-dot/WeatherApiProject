"""
Views for the weather dashboard application
"""
from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.http import require_http_methods
from .utils import get_weather_by_coords, get_weather_by_city
import json


def dashboard(request):
    """
    Render the main weather dashboard page
    """
    return render(request, 'weather/dashboard.html')


@require_http_methods(["POST"])
def get_weather_by_location(request):
    """
    API endpoint to get weather data by coordinates
    
    Expected POST data:
        lat: Latitude
        lon: Longitude
    
    Returns:
        JSON response with weather data or error
    """
    try:
        data = json.loads(request.body)
        lat = data.get('lat')
        lon = data.get('lon')
        
        if lat is None or lon is None:
            return JsonResponse({
                'success': False,
                'error': 'Latitude and longitude are required.'
            }, status=400)
        
        # Validate coordinates
        try:
            lat = float(lat)
            lon = float(lon)
            
            if not (-90 <= lat <= 90):
                return JsonResponse({
                    'success': False,
                    'error': 'Latitude must be between -90 and 90.'
                }, status=400)
            
            if not (-180 <= lon <= 180):
                return JsonResponse({
                    'success': False,
                    'error': 'Longitude must be between -180 and 180.'
                }, status=400)
                
        except (ValueError, TypeError):
            return JsonResponse({
                'success': False,
                'error': 'Invalid coordinate values.'
            }, status=400)
        
        # Fetch weather data
        weather_data = get_weather_by_coords(lat, lon)
        
        if not weather_data.get('success'):
            return JsonResponse(weather_data, status=400)
        
        return JsonResponse(weather_data)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data.'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)


@require_http_methods(["POST"])
def get_weather_by_city_name(request):
    """
    API endpoint to get weather data by city name
    
    Expected POST data:
        city: City name
    
    Returns:
        JSON response with weather data or error
    """
    try:
        data = json.loads(request.body)
        city = data.get('city', '').strip()
        
        if not city:
            return JsonResponse({
                'success': False,
                'error': 'City name is required.'
            }, status=400)
        
        # Fetch weather data
        weather_data = get_weather_by_city(city)
        
        if not weather_data.get('success'):
            return JsonResponse(weather_data, status=400)
        
        return JsonResponse(weather_data)
        
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Invalid JSON data.'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': f'Server error: {str(e)}'
        }, status=500)
