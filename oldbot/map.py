import requests
from geopy.geocoders import Nominatim


def get_coordinates(city_name):
    geolocator = Nominatim(user_agent="transport_calculator")
    location = geolocator.geocode(city_name + ", Россия")
    if location:
        return (location.latitude, location.longitude)
    return None

 
def get_road_distance(coord1, coord2):
    lat1, lon1 = coord1
    lat2, lon2 = coord2

    url = f"http://router.project-osrm.org/route/v1/driving/{lon1},{lat1};{lon2},{lat2}"
    response = requests.get(url)

    if response.status_code == 200:
        data = response.json()
        return data["routes"][0]["distance"] / 1000  # км
    return None
