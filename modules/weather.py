# Placeholder for weather.py
import requests
import streamlit as st
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional, Tuple
import json
from config import config
from utils.db_utils import db_manager
from utils.ui_utils import ui_utils
from utils.translations import translator

class WeatherManager:
    """Weather forecasting and risk notification manager"""
    
    def __init__(self):
        self.api_key = config.OPENWEATHERMAP_API_KEY
        self.base_url = "http://api.openweathermap.org/data/2.5"
        self.geocoding_url = "http://api.openweathermap.org/geo/1.0"
    
    def get_coordinates(self, city_name: str) -> Optional[Tuple[float, float]]:
        """Get latitude and longitude for a city"""
        try:
            url = f"{self.geocoding_url}/direct"
            params = {
                'q': city_name,
                'limit': 1,
                'appid': self.api_key
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                if data:
                    return data[0]['lat'], data[0]['lon']
            
            return None
            
        except Exception as e:
            st.error(f"Error getting coordinates for {city_name}: {str(e)}")
            return None
    
    def get_current_weather(self, lat: float, lon: float) -> Optional[Dict[str, Any]]:
        """Get current weather data"""
        try:
            url = f"{self.base_url}/weather"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=5)
            
            if response.status_code == 200:
                data = response.json()
                
                return {
                    'temperature': round(data['main']['temp']),
                    'feels_like': round(data['main']['feels_like']),
                    'humidity': data['main']['humidity'],
                    'pressure': data['main']['pressure'],
                    'description': data['weather'][0]['description'],
                    'wind_speed': round(data['wind']['speed'] * 3.6, 1),  # Convert m/s to km/h
                    'wind_direction': data['wind'].get('deg', 0),
                    'visibility': data.get('visibility', 0) // 1000,  # Convert to km
                    'sunrise': datetime.fromtimestamp(data['sys']['sunrise']),
                    'sunset': datetime.fromtimestamp(data['sys']['sunset']),
                    'location': f"{data['name']}, {data['sys']['country']}",
                    'icon': data['weather'][0]['icon'],
                    'updated_at': datetime.now()
                }
            else:
                st.error(f"Weather API error: {response.status_code}")
                return None
                
        except Exception as e:
            st.error(f"Error fetching current weather: {str(e)}")
            return None
    
    def get_forecast(self, lat: float, lon: float, days: int = 5) -> Optional[List[Dict[str, Any]]]:
        """Get weather forecast"""
        try:
            url = f"{self.base_url}/forecast"
            params = {
                'lat': lat,
                'lon': lon,
                'appid': self.api_key,
                'units': 'metric'
            }
            
            response = requests.get(url, params=params, timeout=10)
            
            if response.status_code == 200:
                data = response.json()
                forecast_list = []
                
                # Group by date and take one forecast per day
                daily_forecasts = {}
                
                for item in data['list']:
                    date_str = datetime.fromtimestamp(item['dt']).strftime('%Y-%m-%d')
                    hour = datetime.fromtimestamp(item['dt']).hour
                    
                    # Take forecast around noon for daily summary
                    if date_str not in daily_forecasts or abs(hour - 12) < abs(daily_forecasts[date_str]['hour'] - 12):
                        daily_forecasts[date_str] = {
                            'date': datetime.fromtimestamp(item['dt']),
                            'temperature': round(item['main']['temp']),
                            'temp_min': round(item['main']['temp_min']),
                            'temp_max': round(item['main']['temp_max']),
                            'humidity': item['main']['humidity'],
                            'description': item['weather'][0]['description'],
                            'wind_speed': round(item['wind']['speed'] * 3.6, 1),
                            'rain_probability': item.get('pop', 0) * 100,
                            'rain_volume': item.get('rain', {}).get('3h', 0),
                            'icon': item['weather'][0]['icon'],
                            'hour': hour
                        }
                
                # Convert to list and sort by date
                forecast_list = list(daily_forecasts.values())
                forecast_list.sort(key=lambda x: x['date'])
                
                return forecast_list[:days]
            
            else:
                st.error(f"Forecast API error: {response.status_code}")
                return None
                
        except Exception as e:
            st.error(f"Error fetching forecast: {str(e)}")
            return None
    
    def get_weather_for_location(self, location: str) -> Tuple[Optional[Dict], Optional[List[Dict]]]:
        """Get current weather and forecast for a location"""
        # Check cache first
        cached_data = db_manager.get_cached_weather(location, max_age_minutes=60)
        if cached_data:
            return cached_data
        
        # Get coordinates
        coordinates = self.get_coordinates(location)
        if not coordinates:
            return None, None
        
        lat, lon = coordinates
        
        # Get current weather and forecast
        current_weather = self.get_current_weather(lat, lon)
        forecast = self.get_forecast(lat, lon)
        
        # Cache the data
        if current_weather and forecast:
            db_manager.cache_weather_data(location, current_weather, forecast)
        
        return current_weather, forecast
    
    def analyze_weather_risks(self, current_weather: Dict[str, Any], 
                            forecast: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Analyze weather data for farming risks"""
        risks = []
        
        if not current_weather or not forecast:
            return risks
        
        # Current weather risks
        temp = current_weather.get('temperature', 0)
        humidity = current_weather.get('humidity', 0)
        wind_speed = current_weather.get('wind_speed', 0)
        
        # High temperature risk
        if temp > config.RISK_THRESHOLD_TEMP:
            risks.append({
                'type': 'heat_stress',
                'severity': 'high' if temp > 45 else 'medium',
                'title': f'🌡️ High Temperature Alert ({temp}°C)',
                'message': f'Extreme heat detected. Protect crops from heat stress. Increase irrigation frequency.',
                'recommendations': [
                    'Increase watering frequency, especially during early morning or evening',
                    'Provide shade for sensitive crops',
                    'Apply mulch to reduce soil temperature',
                    'Monitor plants for signs of heat stress'
                ]
            })
        
        # Low temperature risk
        if temp < 5:
            risks.append({
                'type': 'frost_risk',
                'severity': 'high' if temp < 0 else 'medium',
                'title': f'❄️ Cold Temperature Alert ({temp}°C)',
                'message': f'Low temperatures may damage crops. Take protective measures.',
                'recommendations': [
                    'Cover sensitive plants with cloth or plastic',
                    'Use frost protection methods like sprinkler systems',
                    'Harvest ready crops before temperature drops further',
                    'Move potted plants to shelter'
                ]
            })
        
        # High wind risk
        if wind_speed > config.RISK_THRESHOLD_WIND:
            risks.append({
                'type': 'wind_damage',
                'severity': 'high' if wind_speed > 40 else 'medium',
                'title': f'💨 Strong Wind Alert ({wind_speed} km/h)',
                'message': f'Strong winds may damage crops and structures.',
                'recommendations': [
                    'Secure or remove loose objects that could become projectiles',
                    'Check and reinforce plant supports and trellises',
                    'Delay spraying operations until winds subside',
                    'Monitor tall crops for lodging'
                ]
            })
        
        # Humidity risks
        if humidity > 85:
            risks.append({
                'type': 'disease_risk',
                'severity': 'medium',
                'title': f'💧 High Humidity Alert ({humidity}%)',
                'message': f'High humidity increases disease risk for crops.',
                'recommendations': [
                    'Improve air circulation around plants',
                    'Monitor for fungal diseases',
                    'Avoid evening watering',
                    'Consider preventive fungicide application'
                ]
            })
        
        # Forecast-based risks
        for day_forecast in forecast[:3]:  # Check next 3 days
            rain_prob = day_forecast.get('rain_probability', 0)
            rain_volume = day_forecast.get('rain_volume', 0)
            forecast_date = day_forecast.get('date', datetime.now()).strftime('%B %d')
            
            # Heavy rain risk
            if rain_volume > config.RISK_THRESHOLD_RAIN:
                risks.append({
                    'type': 'heavy_rain',
                    'severity': 'high' if rain_volume > 25 else 'medium',
                    'title': f'🌧️ Heavy Rain Expected ({forecast_date})',
                    'message': f'Heavy rainfall ({rain_volume}mm) expected. Risk of waterlogging.',
                    'recommendations': [
                        'Ensure proper drainage in fields',
                        'Delay irrigation until after rain',
                        'Harvest ready crops if possible',
                        'Protect stored produce from moisture'
                    ]
                })
            
            # High rain probability
            elif rain_prob > 70:
                risks.append({
                    'type': 'rain_likely',
                    'severity': 'low',
                    'title': f'🌦️ Rain Likely ({forecast_date})',
                    'message': f'{rain_prob}% chance of rain expected.',
                    'recommendations': [
                        'Plan indoor activities for that day',
                        'Delay pesticide/fertilizer application',
                        'Cover harvested crops',
                        'Check equipment is ready for wet conditions'
                    ]
                })
        
        return risks
    
    def show_current_weather(self, weather_data: Dict[str, Any]):
        """Display current weather using UI utils"""
        if weather_data:
            ui_utils.show_weather_card(weather_data)
            
            # Additional details
            with st.expander("🔍 Detailed Weather Information"):
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    st.metric("Feels Like", f"{weather_data['feels_like']}°C")
                    st.metric("Pressure", f"{weather_data['pressure']} hPa")
                
                with col2:
                    st.metric("Visibility", f"{weather_data['visibility']} km")
                    st.metric("Wind Direction", f"{weather_data['wind_direction']}°")
                
                with col3:
                    sunrise_time = weather_data['sunrise'].strftime('%H:%M')
                    sunset_time = weather_data['sunset'].strftime('%H:%M')
                    st.metric("Sunrise", sunrise_time)
                    st.metric("Sunset", sunset_time)
        else:
            st.error("Unable to fetch current weather data")
    
    def show_forecast(self, forecast_data: List[Dict[str, Any]]):
        """Display weather forecast"""
        if not forecast_data:
            st.error("Unable to fetch weather forecast")
            return
        
        st.markdown("### 📅 5-Day Weather Forecast")
        
        # Create columns for each day
        cols = st.columns(len(forecast_data))
        
        for i, day_data in enumerate(forecast_data):
            with cols[i]:
                date_str = day_data['date'].strftime('%a\n%b %d')
                
                # Weather icon mapping
                weather_icons = {
                    '01d': '☀️', '01n': '🌙', '02d': '⛅', '02n': '☁️',
                    '03d': '☁️', '03n': '☁️', '04d': '☁️', '04n': '☁️',
                    '09d': '🌧️', '09n': '🌧️', '10d': '🌦️', '10n': '🌧️',
                    '11d': '⛈️', '11n': '⛈️', '13d': '❄️', '13n': '❄️',
                    '50d': '🌫️', '50n': '🌫️'
                }
                
                icon = weather_icons.get(day_data.get('icon', ''), '🌤️')
                
                st.markdown(
                    f"""
                    <div style="text-align: center; padding: 1rem; 
                                background: white; border-radius: 10px; 
                                box-shadow: 0 2px 4px rgba(0,0,0,0.1);">
                        <p style="font-size: 0.9em; margin: 0; white-space: pre-line;">{date_str}</p>
                        <div style="font-size: 2em; margin: 0.5rem 0;">{icon}</div>
                        <p style="font-size: 1.1em; font-weight: bold; margin: 0;">
                            {day_data['temp_max']}° / {day_data['temp_min']}°
                        </p>
                        <p style="font-size: 0.8em; margin: 0.5rem 0; color: #666;">
                            {day_data['description'].title()}
                        </p>
                        <p style="font-size: 0.8em; margin: 0; color: #007bff;">
                            🌧️ {day_data['rain_probability']:.0f}%
                        </p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
    
    def show_weather_risks(self, risks: List[Dict[str, Any]], farmer_id: int = None):
        """Display weather-based farming risks"""
        if not risks:
            st.success("✅ No immediate weather risks detected for your crops!")
            return
        
        st.markdown("### ⚠️ Weather Risk Alerts")
        
        for risk in risks:
            severity = risk.get('severity', 'medium')
            
            # Severity color coding
            severity_colors = {
                'low': '#28a745',    # Green
                'medium': '#ffc107', # Yellow
                'high': '#dc3545'    # Red
            }
            
            color = severity_colors.get(severity, '#ffc107')
            
            with st.container():
                st.markdown(
                    f"""
                    <div style="background: white; padding: 1.5rem; border-radius: 10px; 
                                box-shadow: 0 2px 8px rgba(0,0,0,0.1); margin: 1rem 0;
                                border-left: 4px solid {color};">
                        <h4 style="color: {color}; margin: 0 0 0.5rem 0;">{risk['title']}</h4>
                        <p style="margin: 0 0 1rem 0; color: #666;">{risk['message']}</p>
                    </div>
                    """,
                    unsafe_allow_html=True
                )
                
                # Show recommendations in expandable section
                with st.expander(f"💡 Recommendations for {risk['type'].replace('_', ' ').title()}"):
                    for rec in risk.get('recommendations', []):
                        st.markdown(f"• {rec}")
                
                # Add to notifications if farmer_id provided
                if farmer_id:
                    db_manager.add_notification(farmer_id, {
                        'notification_type': 'weather_alert',
                        'title': risk['title'],
                        'message': risk['message'],
                        'priority': severity
                    })
    
    def show_weather_page(self, farmer_data: Dict[str, Any]):
        """Main weather page interface"""
        ui_utils.show_header(translator.get_text("weather_forecast"), translator.get_text("farming_advice"))
        
        # Location input
        col1, col2 = st.columns([3, 1])
        
        with col1:
            default_location = farmer_data.get('location', config.DEFAULT_LOCATION['city'])
            location = st.text_input(
                f"📍 {translator.get_text('location')}:",
                value=default_location,
                placeholder="City name (e.g., Mumbai, Delhi)"
            )
        
        with col2:
            st.markdown("<br>", unsafe_allow_html=True)  # Add spacing
            get_weather_btn = st.button(f"🌤️ {translator.get_text('weather_forecast')}", use_container_width=True)
        
        if location and (get_weather_btn or 'last_weather_location' not in st.session_state or 
                        st.session_state.last_weather_location != location):
            
            with st.spinner(translator.get_text("loading")):
                current_weather, forecast = self.get_weather_for_location(location)
                
                if current_weather and forecast:
                    st.session_state.last_weather_location = location
                    st.session_state.current_weather = current_weather
                    st.session_state.forecast = forecast
                    
                    # Show current weather
                    self.show_current_weather(current_weather)
                    
                    st.markdown("---")
                    
                    # Show forecast
                    self.show_forecast(forecast)
                    
                    st.markdown("---")
                    
                    # Analyze and show risks
                    risks = self.analyze_weather_risks(current_weather, forecast)
                    self.show_weather_risks(risks, farmer_data.get('id'))
                    
                else:
                    st.error(translator.get_text("weather_unavailable"))
        
        elif 'current_weather' in st.session_state:
            # Show cached weather data
            self.show_current_weather(st.session_state.current_weather)
            st.markdown("---")
            self.show_forecast(st.session_state.forecast)
            st.markdown("---")
            risks = self.analyze_weather_risks(
                st.session_state.current_weather, 
                st.session_state.forecast
            )
            self.show_weather_risks(risks, farmer_data.get('id'))

# Global weather manager instance
weather_manager = WeatherManager()