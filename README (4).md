# Python Weather App

Shows the current temperature, humidity, conditions, wind speed and a 5-day
forecast for a city, using the OpenWeather API.

## Setup

1. Create a free account at https://openweathermap.org and copy your API key.
   A new key can take a couple of hours to start working.
2. Install the libraries: `pip install -r requirements.txt`
3. Create a file named `.env` next to `weather_app.py` containing:

       OPENWEATHER_KEY=your_key_here

4. Run `python weather_app.py`, type a city, and press Enter on a blank line
   to quit.

## How the API key is protected

- The key is read from `.env` and is not written in the code
- `.env` is listed in `.gitignore`, so Git does not upload it
- Network error details are not printed, because they can include the key
