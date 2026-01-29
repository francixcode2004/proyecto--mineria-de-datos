import streamlit as st
from nlp import procesar_frase

# -------------------------------------------------
# Configuración de la página
# -------------------------------------------------
st.set_page_config(
    page_title="TravelBot",
    page_icon="✈️",
    layout="centered"
)

# -------------------------------------------------
# Interfaz principal
# -------------------------------------------------
st.title("✈️ TravelBot")
st.write("Hola, bienvenido a **TravelBot**. ¿Cómo te puedo ayudar?")

frase = st.text_input(
    "Escribe tu solicitud",
    placeholder="Ej: Comprar tres billetes para el 15 de octubre con Iberia de Quito a Madrid"
)

# -------------------------------------------------
# Procesamiento
# -------------------------------------------------
if st.button("Procesar solicitud"):

    if frase.strip() == "":
        st.warning("⚠️ Por favor ingresa una solicitud")
    else:
        texto = frase.lower()

        # 🔍 Detección mínima de intención de vuelo
        palabras_clave = ["viajar", "vuelo", "boleto", "billete", "comprar", "reservar"]
        es_vuelo = any(p in texto for p in palabras_clave)

        if not es_vuelo:
            st.error(
                "❌ El mensaje no parece una solicitud para agendar un vuelo.\n\n"
                "✈️ Intenta algo como:\n"
                "- *Quiero viajar de Quito a Madrid el 15 de octubre con Iberia*\n"
                "- *Comprar dos boletos de Lima a Miami con Latam*"
            )

        else:
            # 🔧 Modelo interno
            datos = procesar_frase(frase)

            # -------------------------------------------------
            # Validación estricta: TODOS los campos
            # -------------------------------------------------
            faltantes = []

            if datos["origen"] is None:
                faltantes.append("origen")

            if datos["destino"] is None:
                faltantes.append("destino")

            if datos["cantidad"] is None:
                faltantes.append("cantidad")

            if datos["aerolínea"] is None:
                faltantes.append("aerolínea")

            if faltantes:
                st.warning(
                    "⚠️ Tu solicitud está incompleta.\n\n"
                    f"📌 Falta especificar: **{', '.join(faltantes)}**\n\n"
                    "Ejemplo correcto:\n"
                    "*Comprar dos boletos de Quito a Madrid el 15 de octubre con Iberia*"
                )

            else:
                # -------------------------------------------------
                # Vista estructurada para el usuario
                # -------------------------------------------------
                st.success("✈️ Solicitud de viaje completa y válida")

                st.markdown("### 📋 Detalle de tu solicitud de viaje")

                col1, col2 = st.columns(2)

                with col1:
                    st.write("📍 **Origen**:", datos["origen"])
                    st.write("📅 **Fecha**:", datos["fecha"])

                with col2:
                    st.write("🎯 **Destino**:", datos["destino"])
                    st.write("👥 **Pasajeros**:", datos["cantidad"])

                st.write("🛫 **Aerolínea**:", datos["aerolínea"])

                # -------------------------------------------------
                # Modelo interno (JSON)
                # -------------------------------------------------
                with st.expander("⚙️ Modelo interno (JSON)"):
                    st.json({
                        "origen": datos["origen"],
                        "destino": datos["destino"],
                        "fecha": datos["fecha"],
                        "cantidad": datos["cantidad"],
                        "aerolínea": datos["aerolínea"]
                    })
