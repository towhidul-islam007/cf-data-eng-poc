"""
Weather data extractor using OpenWeatherMap API.
This is a sample extractor for demonstration purposes.
"""

import logging
import time
from datetime import datetime
from typing import Any, Dict, List

import pandas as pd
import requests

from config import (
    CITIES,
    MAX_RETRIES,
    RETRY_DELAY,
    WEATHER_API_BASE_URL,
    WEATHER_API_KEY,
)

from .base_extractor import BaseExtractor

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WeatherExtractor(BaseExtractor):
    """Extract weather data from OpenWeatherMap API."""

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize the weather extractor.

        Args:
            config: Configuration dictionary
        """
        super().__init__(config)
        self.api_key = self.config.get("api_key", WEATHER_API_KEY)
        self.base_url = self.config.get("base_url", WEATHER_API_BASE_URL)
        self.cities = self.config.get("cities", CITIES)

        if not self.api_key:
            logger.warning("No API key provided. Using demo mode with mock data.")

    def _make_api_request(self, lat: float, lon: float, retries: int = MAX_RETRIES) -> Dict:
        """
        Make API request with retry logic.

        Args:
            lat: Latitude
            lon: Longitude
            retries: Number of retry attempts

        Returns:
            API response as dictionary
        """
        url = f"{self.base_url}/weather"
        params = {
            "lat": lat,
            "lon": lon,
            "appid": self.api_key,
            "units": "metric"
        }

        for attempt in range(retries):
            try:
                response = requests.get(url, params=params, timeout=10)
                response.raise_for_status()
                return response.json()
            except requests.exceptions.RequestException as e:
                logger.warning(f"Attempt {attempt + 1}/{retries} failed: {str(e)}")
                if attempt < retries - 1:
                    time.sleep(RETRY_DELAY)
                else:
                    logger.error(f"Failed to fetch data after {retries} attempts")
                    raise

    def _generate_mock_data(self) -> List[Dict]:
        """
        Generate mock weather data for demo purposes when API key is not available.

        Returns:
            List of mock weather records
        """
        import random

        logger.info("Generating mock weather data for demo")
        mock_records = []

        for city in self.cities:
            record = {
                "city_name": city["name"],
                "latitude": city["lat"],
                "longitude": city["lon"],
                "temperature": round(random.uniform(-10, 35), 2),
                "feels_like": round(random.uniform(-10, 35), 2),
                "temp_min": round(random.uniform(-15, 30), 2),
                "temp_max": round(random.uniform(-5, 40), 2),
                "pressure": random.randint(980, 1040),
                "humidity": random.randint(20, 100),
                "visibility": random.randint(1000, 10000),
                "wind_speed": round(random.uniform(0, 20), 2),
                "wind_direction": random.randint(0, 360),
                "cloudiness": random.randint(0, 100),
                "weather_main": random.choice(["Clear", "Clouds", "Rain", "Snow", "Mist"]),
                "weather_description": random.choice(["clear sky", "few clouds", "scattered clouds", "light rain"]),
                "timestamp": datetime.utcnow().isoformat(),
            }
            mock_records.append(record)

        return mock_records

    def _parse_weather_data(self, api_response: Dict, city_name: str) -> Dict:
        """
        Parse API response into structured format.

        Args:
            api_response: Raw API response
            city_name: Name of the city

        Returns:
            Parsed weather data
        """
        return {
            "city_name": city_name,
            "latitude": api_response["coord"]["lat"],
            "longitude": api_response["coord"]["lon"],
            "temperature": api_response["main"]["temp"],
            "feels_like": api_response["main"]["feels_like"],
            "temp_min": api_response["main"]["temp_min"],
            "temp_max": api_response["main"]["temp_max"],
            "pressure": api_response["main"]["pressure"],
            "humidity": api_response["main"]["humidity"],
            "visibility": api_response.get("visibility", None),
            "wind_speed": api_response["wind"]["speed"],
            "wind_direction": api_response["wind"].get("deg", None),
            "cloudiness": api_response["clouds"]["all"],
            "weather_main": api_response["weather"][0]["main"],
            "weather_description": api_response["weather"][0]["description"],
            "timestamp": datetime.fromtimestamp(api_response["dt"]).isoformat(),
        }

    def extract(self) -> pd.DataFrame:
        """
        Extract weather data for all configured cities.

        Returns:
            DataFrame containing weather data
        """
        logger.info(f"Starting weather data extraction for {len(self.cities)} cities")

        weather_records = []

        # Use mock data if no API key
        if not self.api_key or self.api_key == "your-api-key-here":
            weather_records = self._generate_mock_data()
        else:
            # Real API extraction
            for city in self.cities:
                try:
                    logger.info(f"Fetching weather for {city['name']}")
                    api_response = self._make_api_request(city["lat"], city["lon"])
                    parsed_data = self._parse_weather_data(api_response, city["name"])
                    weather_records.append(parsed_data)
                    time.sleep(0.5)  # Rate limiting
                except Exception as e:
                    logger.error(f"Error extracting data for {city['name']}: {str(e)}")
                    continue

        # Convert to DataFrame
        df = pd.DataFrame(weather_records)

        # Add metadata
        df = self.add_metadata(df)

        # Validate
        if not self.validate_data(df):
            raise ValueError("Data validation failed")

        logger.info(f"Successfully extracted {len(df)} weather records")
        return df


if __name__ == "__main__":
    # Test the extractor
    extractor = WeatherExtractor()
    data = extractor.extract()
    print(data.head())
    print(f"\nShape: {data.shape}")
    print(f"\nColumns: {data.columns.tolist()}")

