import streamlit as st
from db import conectar, hash_pass

def panel_operadores():
    st.header("👥 Operadores")

    conn = conectar()
    c = conn.cursor()

    # ----- LISTA DE OPERADORES -----
    c.execute("SELECT id, usuario, password FROM usuarios WHERE rol='Operador'")
    operadores = c.fetchall()

    if operadores:
        for op_id, usuario, password in operadores:
            with st.expander(f"👤 {usuario} (ID {op_id})"):
                st.text_input(
                    "Contraseña (hash)",
                    value=password,
                    type="password",
                    key=f"pwd_{op_id}"
                )
    else:
        st.info("No hay operadores registrados")

    st.divider()

    # ----- CREAR OPERADOR -----
    with st.form("nuevo_op"):
        u = st.text_input("Usuario")
        p = st.text_input("Contraseña", type="password")
        ok = st.form_submit_button("Crear operador")

    if ok:
        try:
            c.execute(
                "INSERT INTO usuarios VALUES (NULL,?,?,?)",
                (u, hash_pass(p), "Operador")
            )
            conn.commit()
            st.success("Operador creado correctamente")
            st.rerun()
        except:
            st.error("El usuario ya existe")

    conn.close()
