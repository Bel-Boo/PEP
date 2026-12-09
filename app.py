import requests
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="CostoChef", page_icon="🍰", layout="wide")

# --- App principal (HTML) ---
with open("costochef.html", encoding="utf-8") as f:
    components.html(f.read(), height=1500, scrolling=True)

# --- Asistente IA (Gemini, plan gratuito) ---
st.divider()
st.subheader("✨ Asistente IA")
st.caption("Pregunta sobre recetas, costos, precios de venta o cómo iniciar tu negocio de comida.")

api_key = st.secrets.get("GEMINI_API_KEY", "")
modelo = st.secrets.get("GEMINI_MODEL", "gemini-flash-latest")

if "chat" not in st.session_state:
    st.session_state.chat = []

for m in st.session_state.chat:
    st.chat_message(m["role"]).write(m["text"])

pregunta = st.chat_input("Escribe tu pregunta…")
if pregunta:
    st.session_state.chat.append({"role": "user", "text": pregunta})
    st.chat_message("user").write(pregunta)
    if not api_key:
        respuesta = "El asistente aún no está configurado (falta GEMINI_API_KEY en Secrets)."
    else:
        try:
            contenido = [
                {"role": "user" if m["role"] == "user" else "model",
                 "parts": [{"text": m["text"]}]}
                for m in st.session_state.chat[-10:]
            ]
            r = requests.post(
                f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                headers={"x-goog-api-key": api_key},
                json={
                    "system_instruction": {"parts": [{"text":
                        "Eres un asistente de costos y precios para emprendedores de comida "
                        "en Bolivia. Responde en español, breve y claro, con montos en bolivianos (Bs)."}]},
                    "contents": contenido,
                },
                timeout=30,
            )
            if r.status_code != 200:
                respuesta = f"Error {r.status_code} de Gemini: {r.text[:400]}"
            else:
                respuesta = r.json()["candidates"][0]["content"]["parts"][0]["text"]
        except Exception as e:
            respuesta = f"No pude responder ahora ({type(e).__name__}: {e})."
    st.session_state.chat.append({"role": "assistant", "text": respuesta})
    st.chat_message("assistant").write(respuesta)
