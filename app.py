import json

import streamlit as st

from iata_api import obtener_iata
from nlp import procesar_frase

EMPRESA = "FlightWise"

st.set_page_config(page_title="FlightWise", page_icon="✈️", layout="centered")


def asistent(nombre_empresa: str = EMPRESA) -> None:
    """Renderiza la experiencia de chat requerida por el enunciado."""
    if "timeline" not in st.session_state:
        st.session_state.timeline = [
            {
                "type": "assistant",
                "content": f"Hola, bienvenido a {nombre_empresa}. ¿Cómo te puedo ayudar?"
            }
        ]
        st.session_state.conversation_active = True
        # Limpiar estado legacy si existía
        st.session_state.pop("chat_history", None)
        st.session_state.pop("last_json", None)

    st.title("✈️ FlightWise")
    st.caption("Chatbot para solicitudes de vuelo. Escribe 'salir' para finalizar.")

    for idx, evento in enumerate(st.session_state.timeline):
        if evento["type"] in ("assistant", "user"):
            with st.chat_message(evento["type"]):
                st.markdown(evento["content"])
        elif evento["type"] == "json":
            with st.chat_message("assistant"):
                st.markdown("📄 JSON de respuesta")
                st.json(evento["payload"])
                st.download_button(
                    label="📥 Descargar JSON",
                    data=json.dumps(evento["payload"], indent=2, ensure_ascii=False),
                    file_name="solicitud_vuelo.json",
                    mime="application/json",
                    key=f"download_{idx}"
                )

    if not st.session_state.conversation_active:
        st.info("Conversación finalizada. Recarga la página para comenzar otra consulta.")
        return

    user_prompt = st.chat_input("Describe tu solicitud de vuelo")
    if user_prompt:
        if _handle_user_message(user_prompt):
            st.rerun()


def _handle_user_message(prompt: str) -> bool:
    texto_usuario = prompt.strip()
    if not texto_usuario:
        return False

    st.session_state.timeline.append({"type": "user", "content": texto_usuario})

    if texto_usuario.lower() == "salir":
        st.session_state.timeline.append({
            "type": "assistant",
            "content": "Gracias por utilizar FlightWise. ¡Hasta pronto!"
        })
        st.session_state.conversation_active = False
        return True

    datos = procesar_frase(texto_usuario)

    faltantes = []
    for campo, etiqueta in (
        ("origen", "origen"),
        ("destino", "destino"),
        ("fecha", "fecha"),
        ("cantidad", "pasajeros"),
        ("aerolínea", "aerolínea")
    ):
        if not datos.get(campo):
            faltantes.append(etiqueta)

    if faltantes:
        st.session_state.timeline.append({
            "type": "assistant",
            "content": (
                "Necesito más información para continuar. "
                f"Por favor indica: {', '.join(faltantes)}."
            )
        })
        return True

    iata_from = obtener_iata(datos["origen"])
    iata_to = obtener_iata(datos["destino"])

    if not iata_from or not iata_to:
        st.session_state.timeline.append({
            "type": "assistant",
            "content": (
                "No pude obtener los códigos IATA de las ciudades indicadas. "
                "Verifica los nombres e intenta de nuevo."
            )
        })
        return True

    confirmacion = (
        f"Perfecto, Comienzo la búsqueda de tu viaje a {datos['destino']} "
        f"desde {datos['origen']} para el {datos['fecha']} con {datos['aerolínea']}."
    )

    st.session_state.timeline.append({
        "type": "assistant",
        "content": confirmacion
    })

    json_final = {
        "Origen": datos["origen"],
        "Ciudad Destino": datos["destino"],
        "Nombre Ciudad IATA From": iata_from,
        "IATA To": iata_to,
        "Fecha": datos["fecha"],
        "Pax": datos["cantidad"]
    }

    st.session_state.timeline.append({
        "type": "json",
        "payload": json_final
    })

    st.session_state.timeline.append({
        "type": "assistant",
        "content": (
            "Resumen estructurado: Origen {Origen} ({Nombre Ciudad IATA From}), "
            "Destino {Ciudad Destino} ({IATA To}), Fecha {Fecha}, Cantidad de billetes de avion {Pax}."
        ).format(**json_final)
    })

    return True


asistent()
