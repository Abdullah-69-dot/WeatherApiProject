/**
 * Weather Dashboard - Frontend Logic
 * Handles location detection, weather data fetching, and UI updates
 */

// State management
const state = {
    currentWeather: null,
    isLoading: false,
    hasLocationPermission: null
};

// DOM Elements
const elements = {
    loading: null,
    error: null,
    weatherDisplay: null,
    manualInput: null,
    cityInput: null,
    searchBtn: null
};

/**
 * Initialize the application
 */
function init() {
    console.log('Initializing Weather Dashboard...');
    // Cache DOM elements
    elements.loading = document.getElementById('loading');
    elements.error = document.getElementById('error');
    elements.weatherDisplay = document.getElementById('weather-display');
    elements.manualInput = document.getElementById('manual-input');
    elements.cityInput = document.getElementById('city-input');
    elements.searchBtn = document.getElementById('search-btn');

    // Set up event listeners
    elements.searchBtn.addEventListener('click', handleManualSearch);
    elements.cityInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter') {
            handleManualSearch();
        }
    });

    // Try to get user location automatically
    detectLocation();
}

/**
 * Detect user's location using Geolocation API
 */
function detectLocation() {
    console.log('Attempting to detect location...');
    if (!navigator.geolocation) {
        console.error('Geolocation is not supported by this browser.');
        showError('Geolocation is not supported by your browser. Please enter your city manually.');
        showManualInput();
        return;
    }

    showLoading('Detecting your location...');

    navigator.geolocation.getCurrentPosition(
        // Success callback
        (position) => {
            console.log('Geolocation success:', position.coords);
            const { latitude, longitude } = position.coords;
            fetchWeatherByCoords(latitude, longitude);
        },
        // Error callback
        (error) => {
            console.error('Geolocation error:', error);
            let errorMessage = 'Could not detect your location. ';

            switch (error.code) {
                case error.PERMISSION_DENIED:
                    errorMessage += 'Location permission denied. Please enter your city manually.';
                    break;
                case error.POSITION_UNAVAILABLE:
                    errorMessage += 'Location information unavailable. Please enter your city manually.';
                    break;
                case error.TIMEOUT:
                    errorMessage += 'Location request timed out. Please enter your city manually.';
                    break;
                default:
                    errorMessage += 'Please enter your city manually.';
            }

            showError(errorMessage);
            showManualInput();
        },
        // Options
        {
            enableHighAccuracy: true,
            timeout: 100000,
            maximumAge: 0
        }
    );
}

/**
 * Fetch weather data by coordinates
 */
/**
 * Generic function to fetch weather data from API
 */
async function fetchWeatherData(endpoint, payload) {
    showLoading('Fetching weather data...');

    try {
        const response = await fetch(endpoint, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'X-CSRFToken': getCookie('csrftoken')
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();

        if (data.success) {
            state.currentWeather = data;
            displayWeather(data);
            return true;
        } else {
            showError(data.error || 'Failed to fetch weather data');
            return false;
        }
    } catch (error) {
        showError('Network error. Please check your connection and try again.');
        return false;
    }
}

/**
 * Fetch weather data by coordinates
 */
async function fetchWeatherByCoords(lat, lon) {
    const success = await fetchWeatherData('/api/weather/coords/', { lat, lon });
    if (success) {
        showManualInput(); // Show manual input as alternative
    } else {
        showManualInput();
    }
}

/**
 * Fetch weather data by city name
 */
async function fetchWeatherByCity(cityName) {
    if (!cityName || !cityName.trim()) {
        showError('Please enter a city name');
        return;
    }

    const success = await fetchWeatherData('/api/weather/city/', { city: cityName.trim() });
    if (success) {
        elements.cityInput.value = ''; // Clear input
    }
}

/**
 * Handle manual city search
 */
function handleManualSearch() {
    const city = elements.cityInput.value;
    fetchWeatherByCity(city);
}

/**
 * Display weather data in the UI
 */
function displayWeather(data) {
    hideLoading();
    hideError();

    const { location, weather } = data;

    // Update location display
    const locationHTML = `
        <div class="glass-card location-card fade-in">
            <div class="location-icon">📍</div>
            <div class="location-name">${location.name}</div>
            <div class="location-country">${location.country}</div>
        </div>
    `;

    // Weather icon mapping
    const weatherIcons = {
        'Clear': '☀️',
        'Clouds': '☁️',
        'Rain': '🌧️',
        'Drizzle': '🌦️',
        'Thunderstorm': '⛈️',
        'Snow': '❄️',
        'Mist': '🌫️',
        'Smoke': '🌫️',
        'Haze': '🌫️',
        'Dust': '🌫️',
        'Fog': '🌫️',
        'Sand': '🌫️',
        'Ash': '🌫️',
        'Squall': '💨',
        'Tornado': '🌪️'
    };

    const weatherIcon = weatherIcons[weather.main] || '🌤️';

    // Update weather cards
    const weatherHTML = `
        <div class="weather-main">
            <div class="weather-card slide-up" style="animation-delay: 0.1s">
                <div class="weather-icon">${weatherIcon}</div>
                <div class="weather-value">${weather.temperature}<span class="weather-unit">°C</span></div>
                <div class="weather-label">Temperature</div>
            </div>
            
            <div class="weather-card slide-up" style="animation-delay: 0.2s">
                <div class="weather-icon">💧</div>
                <div class="weather-value">${weather.humidity}<span class="weather-unit">%</span></div>
                <div class="weather-label">Humidity</div>
            </div>
            
            <div class="weather-card slide-up" style="animation-delay: 0.3s">
                <div class="weather-icon">💨</div>
                <div class="weather-value">${weather.wind_speed}<span class="weather-unit">m/s</span></div>
                <div class="weather-label">Wind Speed</div>
            </div>
            
            <div class="weather-card slide-up" style="animation-delay: 0.4s">
                <div class="weather-icon">🌡️</div>
                <div class="weather-value">${weather.feels_like}<span class="weather-unit">°C</span></div>
                <div class="weather-label">Feels Like</div>
            </div>
        </div>
        
        <div class="glass-card weather-description slide-up" style="animation-delay: 0.5s">
            <div class="description-text">${weather.description}</div>
        </div>
    `;

    elements.weatherDisplay.innerHTML = locationHTML + weatherHTML;
    elements.weatherDisplay.classList.remove('hidden');

    // Update body theme based on weather
    updateTheme(weather.main);
}

/**
 * Update page theme based on weather condition
 */
function updateTheme(weatherMain) {
    // Remove all weather classes
    document.body.className = '';

    // Add appropriate weather class
    const weatherClass = `weather-${weatherMain.toLowerCase()}`;
    document.body.classList.add(weatherClass);
}

/**
 * Show loading state
 */
function showLoading(message = 'Loading...') {
    state.isLoading = true;
    elements.loading.querySelector('.loading-text').textContent = message;
    elements.loading.classList.remove('hidden');
    elements.weatherDisplay.classList.add('hidden');
    hideError();
}

/**
 * Hide loading state
 */
function hideLoading() {
    state.isLoading = false;
    elements.loading.classList.add('hidden');
}

/**
 * Show error message
 */
function showError(message) {
    elements.error.querySelector('.message-text').textContent = message;
    elements.error.classList.remove('hidden');
    hideLoading();
}

/**
 * Hide error message
 */
function hideError() {
    elements.error.classList.add('hidden');
}

/**
 * Show manual input section
 */
function showManualInput() {
    elements.manualInput.classList.remove('hidden');
}

/**
 * Get CSRF token from cookies
 */
function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

// Initialize app when DOM is ready
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
} else {
    init();
}
