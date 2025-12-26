"""
Unit tests for Weather Dashboard API endpoints and utilities
"""
from django.test import TestCase, Client, override_settings
from django.urls import reverse
from unittest.mock import patch, Mock
import json
from weather.utils import get_weather_by_coords, get_weather_by_city, format_weather_data


# Override settings for all tests to provide a mock API key
@override_settings(OPENWEATHER_API_KEY='test_api_key_12345')
class WeatherUtilsTestCase(TestCase):
    """Test cases for weather utility functions"""
    
    def setUp(self):
        """Set up test fixtures"""
        self.sample_api_response = {
            'name': 'Cairo',
            'sys': {'country': 'EG'},
            'coord': {'lat': 30.0444, 'lon': 31.2357},
            'main': {
                'temp': 22.5,
                'feels_like': 21.0,
                'humidity': 60,
                'pressure': 1013
            },
            'weather': [
                {
                    'main': 'Clear',
                    'description': 'clear sky',
                    'icon': '01d'
                }
            ],
            'wind': {
                'speed': 3.2,
                'deg': 180
            },
            'clouds': {'all': 10},
            'visibility': 10000,
            'dt': 1640000000
        }
    
    def test_format_weather_data_success(self):
        """Test formatting valid API response"""
        result = format_weather_data(self.sample_api_response)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['location']['name'], 'Cairo')
        self.assertEqual(result['location']['country'], 'EG')
        self.assertEqual(result['weather']['temperature'], 22.5)
        self.assertEqual(result['weather']['humidity'], 60)
        self.assertEqual(result['weather']['wind_speed'], 3.2)
        self.assertEqual(result['weather']['description'], 'Clear Sky')
    
    def test_format_weather_data_invalid(self):
        """Test formatting invalid data"""
        # Pass None to trigger an exception in the function
        result = format_weather_data(None)
        self.assertFalse(result['success'])
        self.assertIn('error', result)
    
    @patch('weather.utils.requests.get')
    def test_get_weather_by_coords_success(self, mock_get):
        """Test successful weather fetch by coordinates"""
        # Mock successful API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = self.sample_api_response
        mock_get.return_value = mock_response
        
        result = get_weather_by_coords(30.0444, 31.2357)
        
        self.assertTrue(result['success'])
        self.assertEqual(result['location']['name'], 'Cairo')
        self.assertIn('weather', result)
    
    @patch('weather.utils.requests.get')
    def test_get_weather_by_coords_invalid_api_key(self, mock_get):
        """Test handling of invalid API key"""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_get.return_value = mock_response
        
        result = get_weather_by_coords(30.0444, 31.2357)
        
        self.assertFalse(result['success'])
        self.assertIn('Invalid API key', result['error'])
    
    @patch('weather.utils.requests.get')
    def test_get_weather_by_coords_not_found(self, mock_get):
        """Test handling of location not found"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        result = get_weather_by_coords(999, 999)
        
        self.assertFalse(result['success'])
        self.assertIn('not found', result['error'])
    
    @patch('weather.utils.requests.get')
    def test_get_weather_by_coords_timeout(self, mock_get):
        """Test handling of request timeout"""
        mock_get.side_effect = Exception('Timeout')
        
        result = get_weather_by_coords(30.0444, 31.2357)
        
        self.assertFalse(result['success'])
        self.assertIn('error', result)
    
    @patch('weather.utils.requests.get')
    def test_get_weather_by_city_success(self, mock_get):
        """Test successful weather fetch by city name"""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = self.sample_api_response
        mock_get.return_value = mock_response
        
        result = get_weather_by_city('Cairo')
        
        self.assertTrue(result['success'])
        self.assertEqual(result['location']['name'], 'Cairo')
    
    @patch('weather.utils.requests.get')
    def test_get_weather_by_city_not_found(self, mock_get):
        """Test handling of city not found"""
        mock_response = Mock()
        mock_response.status_code = 404
        mock_get.return_value = mock_response
        
        result = get_weather_by_city('InvalidCityName123')
        
        self.assertFalse(result['success'])
        self.assertIn('not found', result['error'])
    
    def test_get_weather_by_city_empty_name(self):
        """Test handling of empty city name"""
        result = get_weather_by_city('')
        
        self.assertFalse(result['success'])
        self.assertIn('required', result['error'])


@override_settings(OPENWEATHER_API_KEY='test_api_key_12345')
class WeatherAPIViewsTestCase(TestCase):
    """Test cases for weather API views"""
    
    def setUp(self):
        """Set up test client"""
        self.client = Client()
        self.coords_url = reverse('weather:weather_by_coords')
        self.city_url = reverse('weather:weather_by_city')
    
    @patch('weather.views.get_weather_by_coords')
    def test_get_weather_by_location_success(self, mock_get_weather):
        """Test successful weather fetch by location endpoint"""
        mock_get_weather.return_value = {
            'success': True,
            'location': {'name': 'Cairo', 'country': 'EG'},
            'weather': {'temperature': 22.5}
        }
        
        response = self.client.post(
            self.coords_url,
            data=json.dumps({'lat': 30.0444, 'lon': 31.2357}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['location']['name'], 'Cairo')
    
    def test_get_weather_by_location_missing_params(self):
        """Test error handling for missing parameters"""
        response = self.client.post(
            self.coords_url,
            data=json.dumps({'lat': 30.0444}),  # Missing lon
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
        self.assertIn('required', data['error'])
    
    def test_get_weather_by_location_invalid_lat(self):
        """Test validation of latitude"""
        response = self.client.post(
            self.coords_url,
            data=json.dumps({'lat': 999, 'lon': 31.2357}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
    
    def test_get_weather_by_location_invalid_lon(self):
        """Test validation of longitude"""
        response = self.client.post(
            self.coords_url,
            data=json.dumps({'lat': 30.0444, 'lon': 999}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
    
    def test_get_weather_by_location_invalid_json(self):
        """Test handling of invalid JSON"""
        response = self.client.post(
            self.coords_url,
            data='invalid json',
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
    
    def test_get_weather_by_location_get_method(self):
        """Test that GET method is not allowed"""
        response = self.client.get(self.coords_url)
        self.assertEqual(response.status_code, 405)  # Method Not Allowed
    
    @patch('weather.views.get_weather_by_city')
    def test_get_weather_by_city_name_success(self, mock_get_weather):
        """Test successful weather fetch by city name endpoint"""
        mock_get_weather.return_value = {
            'success': True,
            'location': {'name': 'London', 'country': 'GB'},
            'weather': {'temperature': 15.0}
        }
        
        response = self.client.post(
            self.city_url,
            data=json.dumps({'city': 'London'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['location']['name'], 'London')
    
    def test_get_weather_by_city_name_empty(self):
        """Test error handling for empty city name"""
        response = self.client.post(
            self.city_url,
            data=json.dumps({'city': ''}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
    
    def test_get_weather_by_city_name_missing(self):
        """Test error handling for missing city parameter"""
        response = self.client.post(
            self.city_url,
            data=json.dumps({}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])
    
    @patch('weather.views.get_weather_by_city')
    def test_get_weather_by_city_api_error(self, mock_get_weather):
        """Test handling of API errors"""
        mock_get_weather.return_value = {
            'success': False,
            'error': 'City not found'
        }
        
        response = self.client.post(
            self.city_url,
            data=json.dumps({'city': 'InvalidCity'}),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertFalse(data['success'])


@override_settings(OPENWEATHER_API_KEY='test_api_key_12345')
class DashboardViewTestCase(TestCase):
    """Test cases for dashboard view"""
    
    def setUp(self):
        """Set up test client"""
        self.client = Client()
        self.dashboard_url = reverse('weather:dashboard')
    
    def test_dashboard_loads(self):
        """Test that dashboard page loads successfully"""
        response = self.client.get(self.dashboard_url)
        
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'weather/dashboard.html')
        self.assertContains(response, 'Weather Dashboard')
    
    def test_dashboard_contains_required_elements(self):
        """Test that dashboard contains required UI elements"""
        response = self.client.get(self.dashboard_url)
        
        # Check for important elements
        self.assertContains(response, 'id="loading"')
        self.assertContains(response, 'id="error"')
        self.assertContains(response, 'id="weather-display"')
        self.assertContains(response, 'id="manual-input"')
        self.assertContains(response, 'id="city-input"')
        self.assertContains(response, 'id="search-btn"')
    
    def test_dashboard_loads_static_files(self):
        """Test that dashboard loads CSS and JS files"""
        response = self.client.get(self.dashboard_url)
        
        self.assertContains(response, 'style.css')
        self.assertContains(response, 'dashboard.js')


@override_settings(OPENWEATHER_API_KEY='test_api_key_12345')
class IntegrationTestCase(TestCase):
    """Integration tests for complete workflows"""
    
    def setUp(self):
        """Set up test client"""
        self.client = Client()
    
    @patch('weather.utils.requests.get')
    def test_complete_workflow_by_coords(self, mock_get):
        """Test complete workflow from API call to response"""
        # Mock OpenWeatherMap API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'Cairo',
            'sys': {'country': 'EG'},
            'coord': {'lat': 30.0444, 'lon': 31.2357},
            'main': {'temp': 22.5, 'feels_like': 21.0, 'humidity': 60, 'pressure': 1013},
            'weather': [{'main': 'Clear', 'description': 'clear sky', 'icon': '01d'}],
            'wind': {'speed': 3.2, 'deg': 180},
            'clouds': {'all': 10},
            'visibility': 10000,
            'dt': 1640000000
        }
        mock_get.return_value = mock_response
        
        # Make request to our API
        response = self.client.post(
            reverse('weather:weather_by_coords'),
            data=json.dumps({'lat': 30.0444, 'lon': 31.2357}),
            content_type='application/json'
        )
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['location']['name'], 'Cairo')
        self.assertEqual(data['weather']['temperature'], 22.5)
        self.assertEqual(data['weather']['humidity'], 60)
    
    @patch('weather.utils.requests.get')
    def test_complete_workflow_by_city(self, mock_get):
        """Test complete workflow for city search"""
        # Mock OpenWeatherMap API response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'name': 'London',
            'sys': {'country': 'GB'},
            'coord': {'lat': 51.5074, 'lon': -0.1278},
            'main': {'temp': 15.0, 'feels_like': 14.0, 'humidity': 70, 'pressure': 1010},
            'weather': [{'main': 'Clouds', 'description': 'overcast clouds', 'icon': '04d'}],
            'wind': {'speed': 5.5, 'deg': 220},
            'clouds': {'all': 90},
            'visibility': 8000,
            'dt': 1640000000
        }
        mock_get.return_value = mock_response
        
        # Make request to our API
        response = self.client.post(
            reverse('weather:weather_by_city'),
            data=json.dumps({'city': 'London'}),
            content_type='application/json'
        )
        
        # Verify response
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data['success'])
        self.assertEqual(data['location']['name'], 'London')
        self.assertEqual(data['weather']['temperature'], 15.0)
