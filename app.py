import os
import requests
from flask import Flask, request, jsonify
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Initialize Flask app
app = Flask(__name__)

# --- Configuration ---
# Get the API key from environment variables
API_KEY = os.environ.get("WEATHER_API_KEY")
# Base URL for the OpenWeatherMap API
BASE_URL = "https://api.openweathermap.org/data/2.5/weather"


@app.route('/api/weather', methods=['GET'])
def get_weather():
    """
    API endpoint to get current weather data for a city.
    Expects a 'city' query parameter.
    e.g., /api/weather?city=London
    """
    
    # 1. Check if the API key is configured
    if not API_KEY:
        return jsonify({"error": "API key is missing"}), 500

    # 2. Get the 'city' from query parameters
    city = request.args.get('city')
    if not city:
        return jsonify({"error": "City parameter is required"}), 400

    # 3. Build the request parameters
    params = {
        'q': city,
        'appid': API_KEY,
        'units': 'metric'  # Use 'imperial' for Fahrenheit
    }

    # 4. Make the API call to OpenWeatherMap
    try:
        response = requests.get(BASE_URL, params=params)
        
        # Raise an exception for bad status codes (4xx or 5xx)
        response.raise_for_status()
        
        # 5. Return the successful JSON response
        return jsonify(response.json())

    except requests.exceptions.HTTPError as err:
        # Handle specific HTTP errors from the API
        if err.response.status_code == 404:
            return jsonify({"error": "City not found"}), 404
        elif err.response.status_code == 401:
            return jsonify({"error": "Invalid API key"}), 401
        else:
            return jsonify({"error": "An HTTP error occurred"}), err.response.status_code
            
    except requests.exceptions.RequestException as e:
        # Handle other network-related errors (e.g., connection error)
        return jsonify({"error": f"An error occurred: {e}"}), 500


# This allows running the app directly with `python app.py`
if __name__ == '__main__':
    app.run(debug=True, port=5000)
