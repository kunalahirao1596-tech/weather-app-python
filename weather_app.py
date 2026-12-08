"""Command-line weather app using the OpenWeather API."""

import os
import time
from datetime import datetime, timedelta, timezone

import requests
from dotenv import load_dotenv

BASE_URL = "https://api.openweathermap.org/data/2.5/"
CACHE_SECONDS = 600  # reuse a result for 10 minutes to save requests
cache = {}


def fetch(endpoint, city, key):
    """Return the JSON reply for a city, or None if something goes wrong."""
    cache_key = (endpoint, city.lower())
    if cache_key in cache:
        saved_at, data = cache[cache_key]
        if time.time() - saved_at < CACHE_SECONDS:
            return data

    try:
        response = requests.get(
            BASE_URL + endpoint,
            params={"q": city, "appid": key, "units": "metric"},
            timeout=10,
        )
        if response.status_code == 404:
            print("City not found. Check the spelling.")
        elif response.status_code == 401:
            print("The API key was rejected. A new key can take a couple of hours.")
        elif response.status_code == 429:
            print("Too many requests. Wait a minute and try again.")
        elif response.status_code != 200:
            print("API error:", response.status_code)
        else:
            data = response.json()
            cache[cache_key] = (time.time(), data)
            return data
    except requests.exceptions.RequestException:
        # The error text is not printed because it can contain the API key
        print("Network problem. Check your connection.")
    return None


def description_of(entry):
    """weather is a list in the reply; use its first item if there is one."""
    weather = entry.get("weather") or [{}]
    return weather[0].get("description", "not available")


def show_current(data):
    main_data = data.get("main", {})
    print(f"\nWeather in {data.get('name', '?')}, "
          f"{data.get('sys', {}).get('country', '?')}")
    print(f"  Temperature: {main_data.get('temp', '?')} °C")
    print(f"  Humidity   : {main_data.get('humidity', '?')} %")
    print(f"  Conditions : {description_of(data)}")
    print(f"  Wind speed : {data.get('wind', {}).get('speed', '?')} m/s")


def daily_forecast(data, now=None):
    """Pick the entry nearest to noon for each of the next 5 days."""
    # The offset turns UTC times into the city's local time
    offset = timezone(timedelta(seconds=data.get("city", {}).get("timezone", 0)))
    today = (now or datetime.now(timezone.utc)).astimezone(offset).date()

    best = {}  # date -> (hours away from noon, entry)
    for entry in data.get("list", []):
        if "dt" not in entry:
            continue
        local = datetime.fromtimestamp(entry["dt"], offset)
        distance = abs(local.hour - 12)
        day = local.date()
        if day > today and (day not in best or distance < best[day][0]):
            best[day] = (distance, entry)
    return [(day, best[day][1]) for day in sorted(best)][:5]


def show_forecast(data):
    days = daily_forecast(data)
    if not days:
        print("No forecast available.")
        return
    print(f"\n{'Date':<14}{'Temp (°C)':>10}  Conditions")
    print("-" * 46)
    for day, entry in days:
        temp = entry.get("main", {}).get("temp", "?")
        print(f"{day.strftime('%a %d %b'):<14}{temp:>10}  {description_of(entry)}")


def main():
    load_dotenv()  # reads OPENWEATHER_KEY from the .env file
    key = os.getenv("OPENWEATHER_KEY", "").strip()
    if not key or key == "your_key_here":
        print("No API key found. Add OPENWEATHER_KEY to a .env file.")
        return

    while True:
        city = input("\nCity (blank to quit): ").strip()
        if not city:
            print("Goodbye!")
            break
        current = fetch("weather", city, key)
        if current is None:
            continue
        show_current(current)
        forecast = fetch("forecast", city, key)
        if forecast is not None:
            show_forecast(forecast)


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye!")
