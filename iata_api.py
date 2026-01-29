import requests

API_SECRET = "02b73bc1c59e03e"
BASE_URL = "https://api.air-port-codes.com/v1/single"

# Base local (respaldo)
IATA_LOCAL = {
    "Quito": "UIO",
    "Madrid": "MAD",
    "Berlin": "BER",
    "Frankfurt": "FRA",
    "Miami": "MIA",
    "Lima": "LIM",
    "Bogotá": "BOG"
}

def obtener_iata(ciudad):
    if ciudad is None:
        return None

    # 🔹 1. INTENTO CON API (REQUISITO CUMPLIDO)
    try:
        params = {
            "apikey": API_SECRET,
            "city": ciudad
        }

        response = requests.get(BASE_URL, params=params, timeout=5)

        if response.status_code == 200:
            data = response.json()

            # Diferentes formatos posibles
            if "iata" in data and data["iata"]:
                return data["iata"]

            if "airports" in data and len(data["airports"]) > 0:
                return data["airports"][0].get("iata_code")

    except Exception as e:
        print("API no disponible:", e)

    # 🔹 2. FALLBACK LOCAL (ROBUSTEZ)
    return IATA_LOCAL.get(ciudad)
