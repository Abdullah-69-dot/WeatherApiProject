"""
URL configuration for weather app
"""
from django.urls import path
from . import views

app_name = 'weather'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('api/weather/coords/', views.get_weather_by_location, name='weather_by_coords'),
    path('api/weather/city/', views.get_weather_by_city_name, name='weather_by_city'),
]
