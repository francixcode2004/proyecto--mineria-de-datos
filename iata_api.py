"""Utilidades para resolver códigos IATA a partir del nombre de una ciudad.

La estrategia intenta primero con la API pública de AirLabs (ideal para pruebas),
después con la API de Air-Port-Codes y finalmente recurre a una tabla local
en caso de que el servicio esté caído o la ciudad no exista en los catálogos.
"""

from functools import lru_cache
import os
from typing import List, Optional

import requests
from dotenv import load_dotenv

load_dotenv()

AIRLABS_API_KEY = os.getenv("AIRLABS_API_KEY")
AIRPORT_API_KEY = os.getenv("AIRPORT_API_KEY")
AIRPORT_API_SECRET = os.getenv("AIRPORT_API_SECRET", AIRPORT_API_KEY)

AIRLABS_BASE_URL = "https://airlabs.co/api/v9/airports"
AIRPORT_CODES_BASE_URL = "https://www.air-port-codes.com/api/v1/single"

# Base local (respaldo mínimo)
IATA_LOCAL = {
	"Quito": "UIO",
	"Guayaquil": "GYE",
	"Madrid": "MAD",
	"Berlin": "BER",
	"Frankfurt": "FRA",
	"Miami": "MIA",
	"Lima": "LIM",
	"Bogotá": "BOG",
	"Paris": "CDG",
	"Londres": "LHR",
	"London": "LHR",
	"New York": "JFK",
	"Ciudad De Mexico": "MEX",
	"Mexico": "MEX",
	"Buenos Aires": "EZE"
}


def _call_airlabs(city: str) -> Optional[str]:
	"""Consulta AirLabs y devuelve el primer código IATA disponible."""
	if not AIRLABS_API_KEY or not city:
		return None

	params = {
		"api_key": AIRLABS_API_KEY,
		"city": city,
		"fields": "iata_code,name,city,country_code"
	}

	try:
		response = requests.get(AIRLABS_BASE_URL, params=params, timeout=5)
		response.raise_for_status()
		data = response.json().get("response", [])
		city_lower = city.lower()
		exact_match = None
		fallback_match = None

		for airport in data:
			code = airport.get("iata_code")
			airport_city = (airport.get("city") or "").lower()
			if not code:
				continue

			if airport_city == city_lower:
				exact_match = code
				break

			if fallback_match is None:
				fallback_match = code

		return exact_match or fallback_match
	except requests.RequestException as exc:
		print(f"AirLabs API no disponible: {exc}")
	except ValueError as exc:
		print(f"Respuesta AirLabs inválida: {exc}")

	return None


def _call_airport_codes(city: str) -> Optional[str]:
	"""Consulta Air-Port-Codes con el nombre de la ciudad."""
	if not AIRPORT_API_KEY or not city:
		return None

	headers = {
		"APC-Auth": AIRPORT_API_KEY,
		"APC-Auth-Secret": AIRPORT_API_SECRET,
		"Content-Type": "application/json"
	}
	params = {"term": city}

	try:
		response = requests.get(
			AIRPORT_CODES_BASE_URL,
			headers=headers,
			params=params,
			timeout=5
		)
		response.raise_for_status()
		data = response.json()

		if data.get("iata"):
			return data["iata"]

		if data.get("airport") and data["airport"].get("iata"):
			return data["airport"]["iata"]

		airports = data.get("airports", [])
		if airports:
			return airports[0].get("iata") or airports[0].get("iata_code")

	except requests.RequestException as exc:
		print(f"Air-Port-Codes no disponible: {exc}")
	except ValueError as exc:
		print(f"Respuesta Air-Port-Codes inválida: {exc}")

	return None


def _normalize_city(city: Optional[str]) -> Optional[str]:
	return city.strip().title() if city else None


@lru_cache(maxsize=128)
def obtener_iata(ciudad: Optional[str]) -> Optional[str]:
	"""Devuelve un código IATA utilizando la mejor fuente disponible."""
	ciudad_normalizada = _normalize_city(ciudad)

	if ciudad_normalizada is None:
		return None

	local_code = IATA_LOCAL.get(ciudad_normalizada)
	if local_code:
		return local_code

	for resolver in (_call_airlabs, _call_airport_codes):
		codigo = resolver(ciudad_normalizada)
		if codigo:
			return codigo

	return None


def obtener_iatas_por_ciudad(ciudad: Optional[str]) -> List[str]:
	"""Devuelve todos los códigos IATA disponibles para una ciudad (AirLabs)."""
	ciudad_normalizada = _normalize_city(ciudad)
	if not AIRLABS_API_KEY or ciudad_normalizada is None:
		return []

	params = {
		"api_key": AIRLABS_API_KEY,
		"city": ciudad_normalizada,
		"fields": "iata_code,name,city,country_code"
	}

	try:
		response = requests.get(AIRLABS_BASE_URL, params=params, timeout=5)
		response.raise_for_status()
		registros = response.json().get("response", [])
		iatas = {registro.get("iata_code") for registro in registros if registro.get("iata_code")}
		return sorted(iatas)
	except (requests.RequestException, ValueError) as exc:
		print(f"No se pudo obtener lista de IATAs: {exc}")
		return []


def obtener_iatas_por_pais(codigo_pais: Optional[str]) -> List[str]:
	"""Recupera códigos IATA asociadas a un país (código ISO-2)."""
	if not AIRLABS_API_KEY or not codigo_pais:
		return []

	params = {
		"api_key": AIRLABS_API_KEY,
		"country_code": codigo_pais.upper(),
		"fields": "iata_code,name,city,country_code"
	}

	try:
		response = requests.get(AIRLABS_BASE_URL, params=params, timeout=5)
		response.raise_for_status()
		registros = response.json().get("response", [])
		iatas = {registro.get("iata_code") for registro in registros if registro.get("iata_code")}
		return sorted(iatas)
	except (requests.RequestException, ValueError) as exc:
		print(f"No se pudo obtener IATAs por país: {exc}")
		return []

