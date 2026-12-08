import requests
from config import WEATHER_API_KEY


def get_weather(city: str = "Busan") -> str:
    try:
        # Open-Meteo 지오코딩 + 날씨 조회 (API 키 없이도 동작)
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_res = requests.get(geo_url, params={"name": city, "count": 1, "language": "ko"}, timeout=10)
        geo_res.raise_for_status()
        results = geo_res.json().get("results") or []
        if not results:
            return f"'{city}' 도시의 위치 정보를 찾을 수 없습니다."

        loc = results[0]
        lat, lon = loc["latitude"], loc["longitude"]
        place_name = loc.get("name", city)

        weather_url = "https://api.open-meteo.com/v1/forecast"
        w_res = requests.get(
            weather_url,
            params={
                "latitude": lat,
                "longitude": lon,
                "current": "temperature_2m,relative_humidity_2m,wind_speed_10m",
                "timezone": "Asia/Seoul",
            },
            timeout=10,
        )
        w_res.raise_for_status()
        cur = w_res.json().get("current", {})
        return (
            f"[{place_name} 현재 날씨]\n"
            f"- 기온: {cur.get('temperature_2m')}°C\n"
            f"- 습도: {cur.get('relative_humidity_2m')}%\n"
            f"- 풍속: {cur.get('wind_speed_10m')} m/s"
        )
    except Exception as e:
        return f"날씨 조회 오류 (WEATHER_API_KEY 설정 여부: {bool(WEATHER_API_KEY)}): {e}"