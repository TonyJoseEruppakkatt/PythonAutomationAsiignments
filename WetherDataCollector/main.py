
import requests
import csv
import time


# API URLs
GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"


# Convert weather codes into readable descriptions
def get_weather_description(code):

    weather_codes = {
        0: "Clear sky",
        1: "Mainly clear",
        2: "Partly cloudy",
        3: "Overcast",
        45: "Fog",
        48: "Depositing rime fog",
        51: "Light drizzle",
        53: "Moderate drizzle",
        55: "Dense drizzle",
        61: "Slight rain",
        63: "Moderate rain",
        65: "Heavy rain",
        71: "Slight snow",
        73: "Moderate snow",
        75: "Heavy snow",
        80: "Slight rain showers",
        81: "Moderate rain showers",
        82: "Violent rain showers",
        95: "Thunderstorm"
    }

    return weather_codes.get(code, "Unknown weather")


# Send API request with retry handling
def get_api_data(url, params):

    for attempt in range(3):

        try:

            response = requests.get(
                url,
                params=params,
                timeout=10
            )

            # Retry if server is temporarily unavailable
            if response.status_code == 429 or response.status_code >= 500:

                if attempt < 2:
                    print("API temporarily unavailable. Retrying...")
                    time.sleep(2)
                    continue

            response.raise_for_status()

            return response.json()

        except requests.exceptions.RequestException as error:

            if attempt < 2:
                print("Connection problem. Retrying...")
                time.sleep(2)

            else:
                print("API request failed:", error)
                return None

    return None


# Get latitude and longitude of a city

def get_city_coordinates(city):

    params = {
        "name": city,
        "count": 10,
        "language": "en",
        "format": "json"
    }

    data = get_api_data(GEOCODING_URL, params)

    if not data:
        return None

    results = data.get("results", [])

    if not results:
        print(f"Invalid city name: {city}")
        return None

    # Accept only results classified as a city or town
    for location in results:

        if location.get("feature_code") in ["PPL", "PPLA", "PPLA2", "PPLA3", "PPLA4", "PPLC"]:

            return location

    print(f"'{city}' is not a recognized city.")
    return None


# Collect current weather information
def get_weather(city):

    location = get_city_coordinates(city)

    if location is None:
        return None

    latitude = location["latitude"]
    longitude = location["longitude"]

    params = {
        "latitude": latitude,
        "longitude": longitude,
        "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m"
    }

    data = get_api_data(WEATHER_URL, params)

    if not data:
        return None

    current = data.get("current")

    if not current:
        print(f"Weather information unavailable for {city}")
        return None

    weather_info = {

        "City": location["name"],

        "Temperature": current["temperature_2m"],

        "Humidity": current["relative_humidity_2m"],

        "Weather Description": get_weather_description(
            current["weather_code"]
        ),

        "Wind Speed": current["wind_speed_10m"]

    }

    return weather_info


# Display weather information
def display_weather(weather_data):

    print("\n" + "=" * 65)

    print("              WEATHER INFORMATION REPORT")

    print("=" * 65)

    print(
        f"{'City':<15}"
        f"{'Temp (°C)':<12}"
        f"{'Humidity (%)':<15}"
        f"{'Wind (km/h)':<13}"
        f"{'Description'}"
    )

    print("-" * 65)

    for weather in weather_data:

        print(
            f"{weather['City']:<15}"
            f"{weather['Temperature']:<12}"
            f"{weather['Humidity']:<15}"
            f"{weather['Wind Speed']:<13}"
            f"{weather['Weather Description']}"
        )

    print("=" * 65)


# Save weather information into CSV
def save_to_csv(weather_data):

    if not weather_data:
        print("\nNo weather information available to save.")
        return

    filename = "weather_report.csv"

    fieldnames = [
        "City",
        "Temperature",
        "Humidity",
        "Weather Description",
        "Wind Speed"
    ]

    try:

        with open(filename, "w", newline="", encoding="utf-8-sig") as file:

            writer = csv.DictWriter(
                file,
                fieldnames=fieldnames
            )

            writer.writeheader()

            writer.writerows(weather_data)

        print(f"\nWeather report saved successfully: {filename}")

    except OSError as error:

        print("Error saving CSV file:", error)


def read_cities_from_csv():

    filename = input("Enter CSV file path: ")

    cities = []

    try:

        with open(filename, "r", newline="", encoding="utf-8-sig") as file:

            reader = csv.DictReader(file)

            if not reader.fieldnames or "City" not in reader.fieldnames:
                print("CSV must contain a 'City' column.")
                return []

            for row in reader:

                city = row.get("City", "").strip()

                if city:
                    cities.append(city)

        print(f"\n{len(cities)} cities loaded successfully.")

        return cities

    except FileNotFoundError:

        print("CSV file not found!")

        return []

    except OSError as error:

        print("Error reading CSV file:", error)

        return []


# Main program

def main():

    print("=" * 50)
    print("       API-BASED WEATHER DATA COLLECTOR")
    print("=" * 50)

    print("\n1. Enter cities manually")
    print("2. Read cities from CSV file")

    choice = input("\nSelect an option: ")

    if choice == "1":

        cities_input = input(
            "\nEnter city names separated by commas: "
        )

        cities = [
            city.strip()
            for city in cities_input.split(",")
            if city.strip()
        ]

    elif choice == "2":

        cities = read_cities_from_csv()

    else:

        print("Invalid choice!")
        return

    if not cities:

        print("No cities available!")
        return

    weather_data = []

    for city in cities:

        print(f"\nCollecting weather information for {city}...")

        result = get_weather(city)

        if result:

            weather_data.append(result)

            print(f"Weather collected successfully for {city}")

    if weather_data:

        display_weather(weather_data)

        save_to_csv(weather_data)

    else:

        print("\nNo weather data could be collected.")


if __name__ == "__main__":
    main()
