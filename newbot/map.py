import requests
from geopy.geocoders import Nominatim
from geopy.exc import GeocoderTimedOut
import time
import re


def precise_geocode(address):
    """
    Точное геокодирование с ручной обработкой форматов
    """
    geolocator = Nominatim(user_agent="precise_geocoder_v3")

    # Нормализация адреса
    normalized = normalize_address(address)

    formats = [
        f"{normalized}, Россия",
        f"{normalized}",
        get_landmark_query(normalized),
    ]

    for attempt in range(3):
        for format in formats:
            if not format:
                continue

            try:
                location = geolocator.geocode(format, timeout=10, exactly_one=True)
                if location and is_relevant(location, normalized):
                    return location
            except GeocoderTimedOut:
                time.sleep(1)
            except Exception:
                continue
        time.sleep(1)

    return None


def normalize_address(address):
    """
    Нормализация адреса для лучшего поиска
    """
    replacements = {
        "ул ": "улица ",
        "пр ": "проспект ",
        "пл ": "площадь ",
        "наб ": "набережная ",
        "ш ": "шоссе ",
        "пер ": "переулок ",
    }

    for old, new in replacements.items():
        address = address.replace(old, new)

    address = re.sub(r"\s+", " ", address.strip())
    return address


def get_landmark_query(address):
    """
    Специальные запросы для известных мест
    """
    landmarks = {
        "красная площадь": "Красная площадь, Москва",
        "невский проспект": "Невский проспект, Санкт-Петербург",
        "эрмитаж": "Государственный Эрмитаж, Санкт-Петербург",
        "кремль": "Московский Кремль",
        "дворцовая площадь": "Дворцовая площадь, Санкт-Петербург",
    }

    lower_addr = address.lower()
    for key, value in landmarks.items():
        if key in lower_addr:
            return value

    return None


def is_relevant(location, original_query):
    """
    Проверяет, релевантен ли найденный результат запросу
    """
    original_lower = original_query.lower()
    address_lower = location.address.lower()

    query_words = original_lower.split()
    found_words = sum(1 for word in query_words if word in address_lower)

    return found_words >= len(query_words) * 0.7


def get_road_distance(from_address, to_address):
    """
    Основная функция для получения расстояния между адресами
    """
    print(f"🔍 Ищем: {from_address}")
    loc_from = precise_geocode(from_address)

    print(f"🔍 Ищем: {to_address}")
    loc_to = precise_geocode(to_address)

    if not loc_from or not loc_to:
        return None

    # Маршрутизация через OSRM
    coord_from = (loc_from.longitude, loc_from.latitude)
    coord_to = (loc_to.longitude, loc_to.latitude)

    url = f"http://router.project-osrm.org/route/v1/driving/"
    url += f"{coord_from[0]},{coord_from[1]};{coord_to[0]},{coord_to[1]}"
    url += "?overview=false"

    try:
        response = requests.get(url, timeout=30)
        data = response.json()

        if data.get("code") == "Ok" and data.get("routes"):
            route = data["routes"][0]
            return {
                "distance_km": round(route["distance"] / 1000, 1),
                "time_min": round(route["duration"] / 60, 1),
                "from_address": loc_from.address,
                "to_address": loc_to.address,
            }

    except Exception:
        return None

    return None


# Пример использования
if __name__ == "__main__":
    result = get_road_distance(
        "Москва Красная площадь", "Санкт-Петербург Невский проспект"
    )
    if result:
        print(f"📏 Расстояние: {result['distance_km']} км")
        print(f"⏱️ Время в пути: {result['time_min']} мин")
        print(f"📍 От: {result['from_address']}")
        print(f"📍 До: {result['to_address']}")
    else:
        print("Не удалось построить маршрут")
