import streamlit as st
import pandas as pd
from db import conectar, eliminar_registro_manual


def seccion_registros(usuario, rol, opcion):

    st.header("📑 Registros del Sistema")

    conn = conectar()
    df = pd.DataFrame()

    # ================= ADMINISTRADOR =================
    if rol == "Administrador":

        # 🔵 Movimientos hechos por OPERADORES
        if opcion == "📄 Registros Operadores":
            st.subheader("📄 Movimientos realizados por Operadores")

            query = """
                SELECT usuario, accion, codigo,
                       nombre_dispositivo, responsable,
                       area, fecha
                FROM registros
                WHERE rol = ?
                ORDER BY fecha DESC
            """
            df = pd.read_sql(query, conn, params=("Operador",))

        # 🔵 Movimientos hechos por ADMINISTRADORES
        elif opcion == "🧾 Registros Admin":
            st.subheader("🧾 Movimientos realizados por Administradores")

            query = """
                SELECT usuario, accion, codigo,
                       nombre_dispositivo, responsable,
                       area, fecha
                FROM registros
                WHERE rol = ?
                ORDER BY fecha DESC
            """
            df = pd.read_sql(query, conn, params=("Administrador",))

    # ================= OPERADOR =================
    else:
        st.subheader("📄 Mis Registros")

        query = """
            SELECT accion, codigo,
                   nombre_dispositivo, responsable,
                   area, fecha
            FROM registros
            WHERE usuario = ?
            ORDER BY fecha DESC
        """
        df = pd.read_sql(query, conn, params=(usuario,))

    conn.close()

    # ================= MOSTRAR DATOS =================
    if df.empty:
        st.info("No hay registros disponibles")
    else:
        # 🔥 Renombrar columnas para que el código se vea claramente
        df = df.rename(columns={
            "usuario": "Usuario",
            "accion": "Acción",
            "codigo": "Código",
            "nombre_dispositivo": "Nombre",
            "responsable": "Responsable",
            "area": "Área",
            "fecha": "Fecha"
        })
        st.dataframe(df, use_container_width=True)

    # ================= ELIMINAR REGISTRO (SOLO ADMIN) =================
    if rol == "Administrador" and not df.empty:
        st.divider()
        st.subheader("🗑️ Eliminar registro")

        codigo = st.text_input("Código del registro a eliminar")

        if st.button("Eliminar registro"):
            if codigo:
                eliminado = eliminar_registro_manual(codigo, rol)

                if eliminado:
                    st.success("Registro eliminado correctamente")
                    st.rerun()
                else:
                    st.error("No se pudo eliminar el registro")
            else:
                st.warning("Ingresa un código")
    else:
        # 🚫 Bloqueo explícito para operadores
        if rol != "Administrador":
            st.info("⚠️ Solo los administradores pueden eliminar registros")
