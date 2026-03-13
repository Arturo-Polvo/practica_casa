import streamlit as st
import pandas as pd
import io
from db import (
    conectar,
    generar_codigo_consumible,
    registrar_accion,
    obtener_tipos_consumibles,
    agregar_tipo_consumible,
    eliminar_tipo_consumible
)

# ==================================================
# ============ ADMINISTRAR TIPOS ===================
# ==================================================

def administrar_tipos_consumibles(usuario=None, rol=None):

    st.header("⚙️ Administrar tipos de consumibles")

    tipos = obtener_tipos_consumibles()  # [(codigo, nombre)]

    st.subheader("📋 Tipos registrados")

    if tipos:
        df_tipos = pd.DataFrame(tipos, columns=["Código", "Tipo de Consumible"])
        st.dataframe(df_tipos, use_container_width=True)
    else:
        st.info("No hay tipos registrados.")

    st.markdown("---")

    # -------- AGREGAR --------
    st.subheader("➕ Agregar tipo")
    nuevo = st.text_input("Nombre del nuevo tipo", key="con_tipo_nuevo")

    if st.button("Agregar tipo", key="btn_agregar_tipo"):
        if not nuevo.strip():
            st.warning("Escribe un nombre válido")
        else:
            agregar_tipo_consumible(nuevo.strip(), usuario, rol)
            st.success("Tipo agregado correctamente")
            st.rerun()

    st.markdown("---")

    # -------- ELIMINAR --------
    st.subheader("🗑️ Eliminar tipo")

    if tipos:
        opciones = {f"{codigo} - {nombre}": codigo for codigo, nombre in tipos}
        seleccion = st.selectbox(
            "Selecciona tipo a eliminar",
            list(opciones.keys()),
            key="con_tipo_eliminar"
        )

        if st.button("Eliminar tipo", key="btn_eliminar_tipo"):
            codigo_eliminar = opciones[seleccion]
            eliminar_tipo_consumible(codigo_eliminar, usuario, rol)
            st.warning("Tipo eliminado correctamente")
            st.rerun()
    else:
        st.info("No hay tipos para eliminar.")


# ---------------- LIMPIAR FORMULARIOS ----------------
def limpiar_formulario():
    for k in list(st.session_state.keys()):
        if k.startswith("con_"):
            del st.session_state[k]


# ---------------- FORMULARIO ----------------
def formulario_consumible(data=None):
    return {
        "nombre": st.text_input("Nombre", data[3] if data else "", key="con_nombre"),
        "descripcion": st.text_area("Descripción", data[4] if data else "", key="con_descripcion"),
        "marca": st.text_input("Marca", data[5] if data else "", key="con_marca"),
        "modelo": st.text_input("Modelo", data[6] if data else "", key="con_modelo"),
        "cantidad": st.number_input(
            "Cantidad",
            min_value=0,
            value=int(data[10]) if data and str(data[10]).isdigit() else 0,
            key="con_cantidad"
        ),
        "ubicacion": st.text_input("Ubicación", data[7] if data else "", key="con_ubicacion"),
        "responsable": st.text_input("Responsable", data[8] if data else "", key="con_responsable"),
        "comentarios": st.text_area("Comentarios", data[9] if data else "", key="con_comentarios")
    }


# ---------------- SECCIÓN PRINCIPAL ----------------
def seccion_consumibles(tipo, usuario, rol):

    if tipo == "ADMINISTRAR_TIPOS_CONSUMIBLES":
        administrar_tipos_consumibles(usuario, rol)
        return

    tipos_disponibles = obtener_tipos_consumibles()
    nombre_tipo = ""

    for codigo, nombre in tipos_disponibles:
        if codigo == tipo:
            nombre_tipo = nombre
            break

    st.header(f"🧾 {tipo} - {nombre_tipo}")

    conn = conectar()
    df = pd.read_sql(
        """
        SELECT
            tipo,
            codigo,
            nombre,
            descripcion,
            marca,
            modelo,
            ubicacion,
            responsable,
            comentarios,
            cantidad
        FROM consumibles
        WHERE tipo=?
        ORDER BY codigo
        """,
        conn,
        params=(tipo,)
    )
    conn.close()

    if not df.empty:
        df = df.rename(columns={
            "tipo": "Tipo",
            "codigo": "Código",
            "nombre": "Nombre",
            "descripcion": "Descripción",
            "marca": "Marca",
            "modelo": "Modelo",
            "ubicacion": "Ubicación",
            "responsable": "Responsable",
            "comentarios": "Comentarios",
            "cantidad": "Cantidad"
        })

        st.dataframe(df, use_container_width=True)

        # -------- EXPORTAR --------
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)

        st.download_button(
            "📥 Descargar Excel",
            buffer.getvalue(),
            f"{tipo}.xlsx",
            key="con_export_excel"
        )
    else:
        st.info("No hay consumibles registrados")

    accion = st.radio(
        "Acción",
        ["Agregar", "Editar", "Eliminar", "Mover"],
        horizontal=True,
        key="accion_consumible"
    )

    # ---------------- AGREGAR ----------------
    if accion == "Agregar":

        with st.form("add_con"):
            datos = formulario_consumible()
            ok = st.form_submit_button("Guardar")

        if ok:
            codigo = generar_codigo_consumible(tipo)

            conn = conectar()
            c = conn.cursor()
            c.execute("""
                INSERT INTO consumibles (
                    codigo, tipo, nombre, descripcion,
                    marca, modelo, cantidad,
                    ubicacion, responsable, comentarios
                ) VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (
                codigo, tipo,
                datos["nombre"], datos["descripcion"],
                datos["marca"], datos["modelo"],
                datos["cantidad"],
                datos["ubicacion"], datos["responsable"], datos["comentarios"]
            ))
            conn.commit()
            conn.close()

            registrar_accion(
                usuario,
                rol,
                "AGREGÓ CONSUMIBLE",
                codigo,
                datos["nombre"],
                datos["responsable"],
                tipo
            )

            limpiar_formulario()
            st.success("Consumible agregado correctamente")
            st.rerun()

    # ---------------- EDITAR ----------------
    if accion == "Editar":

        codigo = st.text_input("Código del consumible", key="con_codigo_editar")

        if codigo:
            conn = conectar()
            c = conn.cursor()
            c.execute("SELECT * FROM consumibles WHERE codigo=?", (codigo,))
            data = c.fetchone()
            conn.close()

            if data:
                with st.form("edit_con"):
                    datos = formulario_consumible(data)
                    ok = st.form_submit_button("Guardar cambios")

                if ok:
                    conn = conectar()
                    c = conn.cursor()
                    c.execute("""
                        UPDATE consumibles SET
                        nombre=?, descripcion=?, marca=?, modelo=?,
                        cantidad=?, ubicacion=?, responsable=?, comentarios=?
                        WHERE codigo=?
                    """, (
                        datos["nombre"], datos["descripcion"],
                        datos["marca"], datos["modelo"],
                        datos["cantidad"],
                        datos["ubicacion"], datos["responsable"], datos["comentarios"],
                        codigo
                    ))
                    conn.commit()
                    conn.close()

                    registrar_accion(
                        usuario,
                        rol,
                        "EDITÓ CONSUMIBLE",
                        codigo,
                        datos["nombre"],
                        datos["responsable"],
                        tipo
                    )

                    limpiar_formulario()
                    st.success("Consumible actualizado")
                    st.rerun()

    # ---------------- ELIMINAR ----------------
    if accion == "Eliminar":

        codigo = st.text_input("Código a eliminar", key="con_codigo_eliminar")

        if st.button("Eliminar", key="btn_eliminar_consumible"):
            if not codigo:
                st.warning("Escribe el código")
            else:
                conn = conectar()
                c = conn.cursor()
                c.execute("DELETE FROM consumibles WHERE codigo=?", (codigo,))
                conn.commit()
                conn.close()

                registrar_accion(
                    usuario,
                    rol,
                    "ELIMINÓ CONSUMIBLE",
                    codigo,
                    "",
                    "",
                    tipo
                )

                st.warning("Consumible eliminado")
                st.rerun()

    # ---------------- MOVER ----------------
    if accion == "Mover":

        codigo_actual = st.text_input("Código a mover", key="con_codigo_mover")

        tipos_disponibles = obtener_tipos_consumibles()
        opciones = {f"{codigo} - {nombre}": codigo for codigo, nombre in tipos_disponibles}

        nuevo_tipo_label = st.selectbox(
            "Mover a",
            list(opciones.keys()),
            key="con_mover_tipo"
        )
        nuevo_tipo_codigo = opciones[nuevo_tipo_label]

        if st.button("Mover", key="btn_mover_consumible"):

            if not codigo_actual:
                st.warning("Escribe el código")
                return

            conn = conectar()
            c = conn.cursor()

            c.execute("SELECT * FROM consumibles WHERE codigo=?", (codigo_actual,))
            data = c.fetchone()

            if not data:
                st.error("El código no existe")
                conn.close()
                return

            nuevo_codigo = generar_codigo_consumible(nuevo_tipo_codigo)

            c.execute("""
                INSERT INTO consumibles (
                    codigo, tipo, nombre, descripcion,
                    marca, modelo, cantidad,
                    ubicacion, responsable, comentarios
                ) VALUES (?,?,?,?,?,?,?,?,?,?)
            """, (
                nuevo_codigo,
                nuevo_tipo_codigo,
                data[3],
                data[4],
                data[5],
                data[6],
                data[10],
                data[7],
                data[8],
                data[9]
            ))

            c.execute("DELETE FROM consumibles WHERE codigo=?", (codigo_actual,))
            conn.commit()
            conn.close()

            registrar_accion(
                usuario,
                rol,
                f"MOVIÓ CONSUMIBLE A {nuevo_tipo_codigo}",
                nuevo_codigo,
                data[3],
                data[8],
                nuevo_tipo_codigo
            )

            st.success(f"Consumible movido correctamente. Nuevo código: {nuevo_codigo}")
            st.rerun()

