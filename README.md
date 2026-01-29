# ✈️ FlightWise - Asistente de Reservas de Vuelos

Sistema de procesamiento de lenguaje natural para la gestión de solicitudes de vuelos. Analiza frases en español, conversa con el usuario estilo chatbot y extrae información relevante como origen, destino, fecha, cantidad de pasajeros y aerolínea.

## 📋 Descripción

FlightWise es una aplicación web desarrollada con Streamlit que permite a los usuarios solicitar vuelos mediante lenguaje natural. El sistema:

1. **Inicia un chatbot** con la función `asistent()` que guía la conversación
2. **Procesa el texto** usando técnicas de NLP para extraer entidades
3. **Obtiene códigos IATA** mediante las APIs de AirLabs (pruebas) y Air-Port-Codes
4. **Genera un JSON estructurado** con toda la información del vuelo

## 🚀 Instalación

### Prerrequisitos
- Python 3.8 o superior
- pip (gestor de paquetes de Python)

### Pasos

1. **Clonar el repositorio**
   ```bash
   git clone <url-del-repositorio>
   cd app
   ```

2. **Crear un entorno virtual** (recomendado)
   ```bash
   python -m venv venv
   source venv/bin/activate  # Linux/Mac
   venv\Scripts\activate     # Windows
   ```

3. **Instalar dependencias**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configurar variables de entorno**
   
   Crear un archivo `.env` en la raíz del proyecto:
   ```env
   AIRPORT_API_KEY=tu_api_key_air_port_codes
   AIRLABS_API_KEY=tu_api_key_airlabs
   ```
   
   > Air-Port-Codes: https://www.air-port-codes.com/
   
   > AirLabs (modo test): https://airlabs.co/

## 💻 Uso

Ejecutar la aplicación:
```bash
streamlit run app.py
```

La aplicación se abrirá en tu navegador en `http://localhost:8501`

### Flujo del chatbot

1. Al cargar la app se ejecuta `asistent()` y se muestra el saludo “Hola, bienvenido a FlightWise Airlines. ¿Cómo te puedo ayudar?”
2. Escribe solicitudes como: “Billete de Quito a Madrid con Iberia para el 15 de agosto, somos 3 pasajeros”
3. El bot responde “Perfecto, Comienzo la búsqueda…” e informa los códigos IATA junto al JSON final
4. Escribe `salir` para terminar la conversación

### Ejemplos de solicitudes válidas:
- "Comprar tres billetes para el 15 de octubre con Iberia de Quito a Madrid"
- "Quiero viajar de Lima a Miami el 20 de agosto con Latam"
- "Reservar dos boletos de Bogotá a Berlin con Lufthansa para el 5 de diciembre"

## 📁 Estructura del Proyecto

```
app/
├── app.py              # Interfaz principal con Streamlit
├── nlp.py              # Procesamiento de lenguaje natural
├── iata_api.py         # Integración AirLabs + Air-Port-Codes
├── requirements.txt    # Dependencias del proyecto
├── .env                # Variables de entorno (no incluido en git)
├── .gitignore          # Archivos ignorados por git
└── README.md           # Este archivo
```

## 📊 Formato de Salida JSON

El sistema genera un JSON con la siguiente estructura:

```json
{
    "origen": "Madrid",
    "destino": "Frankfurt",
    "iata_from": "MAD",
    "iata_to": "FRA",
    "fecha": "15-08-2021",
    "pax": 3
}
```

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `origen` | String | Nombre de la ciudad de origen |
| `destino` | String | Nombre de la ciudad de destino |
| `iata_from` | String (3 chars) | Código IATA del aeropuerto de origen |
| `iata_to` | String (3 chars) | Código IATA del aeropuerto de destino |
| `fecha` | String | Fecha en formato dd-mm-yyyy |
| `pax` | Integer | Número de pasajeros |

## 🔧 APIs externas

- **AirLabs**: primera fuente para resolver los códigos IATA (ideal para pruebas rápidas).
- **Air-Port-Codes**: segunda fuente respaldada por el enunciado.
- **Fallback local**: diccionario mínimo para ciudades comunes.

## 🛠️ Tecnologías Utilizadas

- **Python 3.x** - Lenguaje de programación
- **Streamlit** - Framework para la interfaz web
- **Requests** - Cliente HTTP para consumo de APIs
- **python-dotenv** - Gestión de variables de entorno
- **Regex** - Procesamiento de texto

## 👥 Autores

Proyecto desarrollado para la materia de Minería de Datos - 8vo Semestre

## 📄 Licencia

Este proyecto es de uso académico.
