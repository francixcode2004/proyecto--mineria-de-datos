import re
from datetime import datetime

# Diccionario de meses en español a número
MESES = {
    "enero": "01",
    "febrero": "02",
    "marzo": "03",
    "abril": "04",
    "mayo": "05",
    "junio": "06",
    "julio": "07",
    "agosto": "08",
    "septiembre": "09",
    "octubre": "10",
    "noviembre": "11",
    "diciembre": "12"
}

CIUDADES_NORMALIZADAS = {
    "quito": "Quito",
    "guayaquil": "Guayaquil",
    "madrid": "Madrid",
    "berlin": "Berlin",
    "frankfurt": "Frankfurt",
    "franfurt": "Frankfurt",
    "miami": "Miami",
    "lima": "Lima",
    "bogotá": "Bogotá",
    "bogota": "Bogotá",
    "paris": "Paris",
    "londres": "Londres",
    "new york": "New York",
    "barcelona": "Barcelona",
    "roma": "Roma",
    "amsterdam": "Amsterdam",
    "mexico": "Mexico",
    "méxico": "Mexico",
    "buenos aires": "Buenos Aires"
}

def convertir_fecha_formato(fecha_texto):
    """
    Convierte una fecha en formato '15 de agosto' a 'dd-mm-yyyy'.
    Si no se especifica año, usa el año actual.
    
    Args:
        fecha_texto (str): Fecha en formato natural (ej: '15 de agosto')
    
    Returns:
        str: Fecha en formato dd-mm-yyyy o None si no se puede convertir
    """
    if fecha_texto is None:
        return None
    
    try:
        # Patrón: día de mes (con año opcional)
        patron = r'(\d{1,2})\s+de\s+(\w+)(?:\s+(?:de|del)?\s+(\d{4}))?'
        match = re.search(patron, fecha_texto.lower())
        
        if match:
            dia = match.group(1).zfill(2)  # Asegurar 2 dígitos
            mes_nombre = match.group(2)
            año = match.group(3)
            
            # Obtener número del mes
            mes = MESES.get(mes_nombre)
            if mes is None:
                return fecha_texto  # Si no reconoce el mes, devolver original
            
            # Si no hay año, usar el año actual
            if año is None:
                año = str(datetime.now().year)
            
            return f"{dia}-{mes}-{año}"
        
        return fecha_texto
    except:
        return fecha_texto

def procesar_frase(frase):
    """
    Procesa una frase en lenguaje natural y extrae información del vuelo.
    
    Args:
        frase (str): Solicitud del usuario en lenguaje natural
    
    Returns:
        dict: Diccionario con origen, destino, fecha, cantidad y aerolínea
    """
    texto = frase.lower()

    # -------------------------
    # Cantidad (tokenización léxica)
    # -------------------------
    numeros = {
        "uno": 1,
        "un": 1,
        "una": 1,
        "dos": 2,
        "tres": 3,
        "cuatro": 4,
        "cinco": 5,
        "seis": 6,
        "siete": 7,
        "ocho": 8,
        "nueve": 9,
        "diez": 10
    }

    cantidad_match = re.search(r'\b(\d+|uno|un|una|dos|tres|cuatro|cinco|seis|siete|ocho|nueve|diez)\b', texto)
    if cantidad_match:
        token = cantidad_match.group()
        cantidad = numeros.get(token, int(token) if token.isdigit() else 1)
    else:
        cantidad = 1

    # -------------------------
    # Fecha (reconocimiento de patrón temporal)
    # -------------------------
    fecha_match = re.search(r'\d{1,2}\s+de\s+\w+(?:\s+(?:de|del)?\s+\d{4})?', texto)
    fecha_texto = fecha_match.group() if fecha_match else None
    
    # Convertir al formato dd-mm-yyyy
    fecha = convertir_fecha_formato(fecha_texto)

    # -------------------------
    # Aerolínea (entidad de dominio)
    # -------------------------
    aerolineas = ["iberia", "lufthansa", "latam", "avianca", "klm", "air france", "american airlines", "delta", "united"]
    aerolinea = None
    for a in aerolineas:
        if a in texto:
            aerolinea = a.title()
            break

    # -------------------------
    # Origen y destino (entidades geográficas)
    # -------------------------
    coincidencias = []
    for token, nombre_normalizado in CIUDADES_NORMALIZADAS.items():
        patron = rf'(?<!\w){re.escape(token)}(?!\w)'
        for match in re.finditer(patron, texto):
            coincidencias.append((match.start(), nombre_normalizado))

    coincidencias.sort(key=lambda item: item[0])
    encontradas = [nombre for _, nombre in coincidencias]

    origen = encontradas[0] if len(encontradas) > 0 else None
    destino = encontradas[1] if len(encontradas) > 1 else None

    # -------------------------
    # JSON final con datos procesados
    # -------------------------
    return {
        "origen": origen,
        "destino": destino,
        "fecha": fecha,
        "cantidad": cantidad,  # Ahora es int
        "aerolínea": aerolinea
    }
