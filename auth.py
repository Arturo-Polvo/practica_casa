import streamlit as st
from db import conectar, hash_pass

def login():
    st.title("🔐 Inicio de sesión")

    with st.form("login"):
        u = st.text_input("Usuario")
        p = st.text_input("Contraseña", type="password")
        ok = st.form_submit_button("Entrar")

    if ok:
        conn = conectar()
        c = conn.cursor()
        c.execute(
            "SELECT usuario, rol FROM usuarios WHERE usuario=? AND password=?",
            (u, hash_pass(p))
        )
        data = c.fetchone()
        conn.close()

        if data:
            st.session_state.login = True
            st.session_state.usuario = data[0]
            st.session_state.rol = data[1]
            st.rerun()
        else:
            st.error("Credenciales incorrectas")
