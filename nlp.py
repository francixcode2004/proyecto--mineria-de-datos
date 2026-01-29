import re

def procesar_frase(frase):
    texto = frase.lower()

    # -------------------------
    # Cantidad (tokenización léxica)
    # -------------------------
    numeros = {
        "uno": "1",
        "dos": "2",
        "tres": "3",
        "cuatro": "4",
        "cinco": "5"
    }

    cantidad_match = re.search(r'\b(\d+|uno|dos|tres|cuatro|cinco)\b', texto)
    if cantidad_match:
        token = cantidad_match.group()
        cantidad = numeros.get(token, token)
    else:
        cantidad = "1"

    # -------------------------
    # Fecha (reconocimiento de patrón temporal)
    # -------------------------
    fecha_match = re.search(r'\d{1,2}\s+de\s+\w+', texto)
    fecha = fecha_match.group() if fecha_match else None

    # -------------------------
    # Aerolínea (entidad de dominio)
    # -------------------------
    aerolineas = ["iberia", "lufthansa", "latam", "avianca", "klm"]
    aerolinea = None
    for a in aerolineas:
        if a in texto:
            aerolinea = a.title()
            break

    # -------------------------
    # Origen y destino (entidades geográficas)
    # -------------------------
    ciudades = ["quito", "madrid", "berlin", "miami", "lima", "bogotá"]
    encontradas = [c.title() for c in ciudades if c in texto]

    origen = encontradas[0] if len(encontradas) > 0 else None
    destino = encontradas[1] if len(encontradas) > 1 else None

    # -------------------------
    # JSON final (Avance 2)
    # -------------------------
    return {
        "origen": origen,
        "destino": destino,
        "fecha": fecha,
        "cantidad": cantidad,
        "aerolínea": aerolinea
    }
