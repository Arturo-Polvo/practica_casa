import streamlit as st
import pandas as pd
import io
from db import (
    conectar,
    generar_codigo_unico,
    registrar_accion,
    obtener_tipos_dispositivos,
    agregar_tipo_dispositivo,
    eliminar_tipo_dispositivo
)

# ==================================================
# ============ ADMINISTRAR TIPOS ===================
# ==================================================

def administrar_tipos(usuario=None, rol=None):
    st.header("⚙️ Administrar tipos de dispositivos")

    tipos = obtener_tipos_dispositivos()  # [(codigo, nombre)]

    st.subheader("📋 Tipos registrados")

    if tipos:
        df_tipos = pd.DataFrame(tipos, columns=["Código", "Tipo de Dispositivo"])
        st.dataframe(df_tipos, use_container_width=True)
    else:
        st.info("No hay tipos registrados.")

    st.markdown("---")

    # -------- AGREGAR --------
    st.subheader("➕ Agregar tipo")
    nuevo = st.text_input("Nombre del tipo")

    if st.button("Agregar tipo"):
        if not nuevo.strip():
            st.warning("Escribe un nombre")
        else:
            agregar_tipo_dispositivo(nuevo.strip(), usuario, rol)
            st.success("Tipo agregado")
            st.rerun()

    st.markdown("---")

    # -------- ELIMINAR --------
    st.subheader("🗑️ Eliminar tipo")

    if tipos:
        opciones = {f"{codigo} - {nombre}": codigo for codigo, nombre in tipos}
        seleccion = st.selectbox("Tipo a eliminar", list(opciones.keys()))

        if st.button("Eliminar tipo"):
            codigo_eliminar = opciones[seleccion]
            eliminar_tipo_dispositivo(codigo_eliminar, usuario, rol)
            st.warning("Tipo eliminado junto con sus equipos")
            st.rerun()
    else:
        st.info("No hay tipos para eliminar.")

# ---------------------------
# LIMPIAR FORMULARIOS
# ---------------------------
def limpiar_formulario():
    for k in list(st.session_state.keys()):
        if k.startswith("eq_") or k.startswith("cod_") or k.startswith("ver_"):
            del st.session_state[k]

# ---------------------------
# FORMULARIO
# ---------------------------
def formulario_equipo(data=None):
    return {
        "caracteristicas": st.text_area("Características / Estado del Equipo", data[3] if data else "", key="eq_caracteristicas"),
        "nombre": st.text_input("Nombre del Dispositivo", data[4] if data else "", key="eq_nombre"),
        "ubicacion": st.text_input("Ubicación física del equipo", data[5] if data else "", key="eq_ubicacion"),
        "responsable": st.text_input("Responsable", data[6] if data else "", key="eq_responsable"),
        "marca": st.text_input("Marca", data[7] if data else "", key="eq_marca"),
        "modelo": st.text_input("Modelo", data[8] if data else "", key="eq_modelo"),
        "serie": st.text_input("No. Serie", data[9] if data else "", key="eq_serie"),
        "area": st.text_input("Área", data[10] if data else "", key="eq_area"),
        "ip": st.text_input("Dirección IP", data[11] if data else "", key="eq_ip"),
        "mac": st.text_input("Dirección MAC", data[12] if data else "", key="eq_mac"),
        "tipo_red": st.text_input("Tipo de Red", data[13] if data else "", key="eq_tipo_red"),
        "licencia_so": st.text_input("Licencia SO", data[14] if data else "", key="eq_licencia_so"),
        "sistema": st.text_input("Sistema Operativo", data[15] if data else "", key="eq_sistema"),
        "licencia_office": st.text_input("Licencia Office Vigencia", data[16] if data else "", key="eq_licencia_office"),
        "antivirus": st.text_input("Fecha (renovación) Antivirus", data[17] if data else "", key="eq_antivirus"),
        "cuenta": st.text_input("Cuenta de Ingreso", data[18] if data else "", key="eq_cuenta"),
        "drive": st.text_input("Cuenta de Ingreso DRIVE", data[19] if data else "", key="eq_drive"),
        "contrasena": st.text_input("Contraseña", data[20] if data else "", type="password", key="eq_contrasena"),
        "comentarios": st.text_area("Comentarios", data[21] if data else "", key="eq_comentarios")
    }

# ---------------------------
# SECCIÓN EQUIPOS
# ---------------------------
def seccion_equipos(tipo, usuario, rol):

    if tipo == "ADMINISTRAR_TIPOS":
        administrar_tipos(usuario, rol)
        return

    st.header(f"📋 {tipo}")

    if "ultimo_tipo" not in st.session_state:
        st.session_state.ultimo_tipo = tipo

    if st.session_state.ultimo_tipo != tipo:
        limpiar_formulario()
        st.session_state.ultimo_tipo = tipo

    conn = conectar()
    df = pd.read_sql("""
        SELECT 
            codigo,
            caracteristicas,
            nombre_dispositivo,
            ubicacion,
            responsable,
            marca,
            modelo,
            serie,
            area,
            ip,
            mac,
            tipo_red,
            licencia_so,
            sistema_operativo,
            licencia_office,
            fecha_antivirus,
            cuenta_ingreso,
            cuenta_drive,
            contrasena,
            comentarios
        FROM equipos
        WHERE tipo=?
        ORDER BY codigo
    """, conn, params=(tipo,))
    conn.close()

    if not df.empty:
        df.columns = [
            "Código","Características / Estado","Nombre","Ubicación","Responsable",
            "Marca","Modelo","Serie","Área","IP","MAC","Tipo Red","Licencia SO",
            "Sistema","Licencia Office","Antivirus","Cuenta","Drive","Contraseña","Comentarios"
        ]
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No hay equipos registrados")

    # -------- EXPORTAR --------
    if not df.empty:
        buffer = io.BytesIO()
        with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
            df.to_excel(writer, index=False)
        st.download_button("📥 Descargar Excel", buffer.getvalue(), f"{tipo}.xlsx")

    accion = st.radio(
    "Acción",
    ["Agregar", "Editar", "Eliminar", "Mover"],
    key="accion_equipo",
    horizontal=True  # 🔥 esto lo pone en una línea horizontal
)


    # ---------------- MOVER ----------------
    if accion == "Mover":
        codigo = st.text_input("Código a mover", key="cod_mover")

        tipos_disponibles = obtener_tipos_dispositivos()  # [(codigo, nombre)]
        opciones = {f"{c} - {n}": n for c, n in tipos_disponibles}  # usar nombre

        nuevo_tipo_label = st.selectbox("Mover a", list(opciones.keys()))
        nuevo_tipo_nombre = opciones[nuevo_tipo_label]

        if st.button("Mover equipo"):
            if not codigo:
                st.warning("Escribe el código")
                return

            if nuevo_tipo_nombre == tipo:
                st.warning("⚠️ El equipo ya pertenece a este tipo")
                return

            with conectar() as conn:
                c = conn.cursor()
                c.execute(
                    "SELECT nombre_dispositivo, responsable, area FROM equipos WHERE codigo=? AND tipo=?",
                    (codigo, tipo)
                )
                data = c.fetchone()

                if not data:
                    st.error("El código no existe")
                    return

                nuevo_codigo = generar_codigo_unico(nuevo_tipo_nombre)

                c.execute(
                    "UPDATE equipos SET codigo=?, tipo=? WHERE codigo=? AND tipo=?",
                    (nuevo_codigo, nuevo_tipo_nombre, codigo, tipo)
                )
                conn.commit()

            registrar_accion(
                usuario,
                rol,
                f"MOVIÓ a {nuevo_tipo_nombre}",
                nuevo_codigo,
                data[0],
                data[1],
                data[2]
            )

            limpiar_formulario()
            st.success("🔄 Equipo movido correctamente")
            st.rerun()

    # ---------------- AGREGAR ----------------
    if accion == "Agregar":
        st.subheader("➕ Agregar equipo")
        datos = formulario_equipo()

        if st.button("Guardar equipo"):
            nuevo_codigo = generar_codigo_unico(tipo)

            with conectar() as conn:
                c = conn.cursor()
                c.execute("""
                    INSERT INTO equipos (
                        codigo, tipo, caracteristicas, nombre_dispositivo,
                        ubicacion, responsable, marca, modelo, serie,
                        area, ip, mac, tipo_red, licencia_so,
                        sistema_operativo, licencia_office, fecha_antivirus,
                        cuenta_ingreso, cuenta_drive, contrasena, comentarios
                    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
                """, (
                    nuevo_codigo, tipo,
                    datos["caracteristicas"], datos["nombre"],
                    datos["ubicacion"], datos["responsable"],
                    datos["marca"], datos["modelo"], datos["serie"],
                    datos["area"], datos["ip"], datos["mac"],
                    datos["tipo_red"], datos["licencia_so"],
                    datos["sistema"], datos["licencia_office"],
                    datos["antivirus"], datos["cuenta"],
                    datos["drive"], datos["contrasena"],
                    datos["comentarios"]
                ))
                conn.commit()

            registrar_accion(
                usuario,
                rol,
                "AGREGÓ",
                nuevo_codigo,
                datos["nombre"],
                datos["responsable"],
                datos["area"]
            )

            limpiar_formulario()
            st.success("✅ Equipo agregado correctamente")
            st.rerun()


    # ---------------- EDITAR ----------------
    if accion == "Editar":

        st.subheader("✏️ Editar equipo")

        codigo_editar = st.text_input("Código a editar", key="cod_editar")

        if st.button("Cargar equipo"):
            with conectar() as conn:
                c = conn.cursor()
                c.execute("SELECT * FROM equipos WHERE codigo=? AND tipo=?", (codigo_editar, tipo))
                data = c.fetchone()

            if not data:
                st.error("Código no encontrado")
            else:
                st.session_state["ver_editar"] = data

        if "ver_editar" in st.session_state:
            datos = formulario_equipo(st.session_state["ver_editar"])

            if st.button("Actualizar equipo"):
                with conectar() as conn:
                    c = conn.cursor()
                    c.execute("""
                        UPDATE equipos SET
                            caracteristicas=?, nombre_dispositivo=?,
                            ubicacion=?, responsable=?, marca=?,
                            modelo=?, serie=?, area=?, ip=?, mac=?,
                            tipo_red=?, licencia_so=?, sistema_operativo=?,
                            licencia_office=?, fecha_antivirus=?,
                            cuenta_ingreso=?, cuenta_drive=?, contrasena=?, comentarios=?
                        WHERE codigo=? AND tipo=?
                    """, (
                        datos["caracteristicas"], datos["nombre"],
                        datos["ubicacion"], datos["responsable"],
                        datos["marca"], datos["modelo"], datos["serie"],
                        datos["area"], datos["ip"], datos["mac"],
                        datos["tipo_red"], datos["licencia_so"],
                        datos["sistema"], datos["licencia_office"],
                        datos["antivirus"], datos["cuenta"],
                        datos["drive"], datos["contrasena"],
                        datos["comentarios"],
                        codigo_editar, tipo
                    ))
                    conn.commit()

                registrar_accion(
                    usuario,
                    rol,
                    "EDITÓ",
                    codigo_editar,
                    datos["nombre"],
                    datos["responsable"],
                    datos["area"]
                )

                limpiar_formulario()
                st.success("✏️ Equipo actualizado correctamente")
                st.rerun()


    # ---------------- ELIMINAR ----------------
    if accion == "Eliminar":

        st.subheader("🗑️ Eliminar equipo")

        codigo_eliminar = st.text_input("Código a eliminar", key="cod_eliminar")

        if st.button("Eliminar equipo"):
            with conectar() as conn:
                c = conn.cursor()
                c.execute(
                    "SELECT nombre_dispositivo, responsable, area FROM equipos WHERE codigo=? AND tipo=?",
                    (codigo_eliminar, tipo)
                )
                data = c.fetchone()

                if not data:
                    st.error("Código no encontrado")
                    return

                c.execute("DELETE FROM equipos WHERE codigo=? AND tipo=?", (codigo_eliminar, tipo))
                conn.commit()

            registrar_accion(
                usuario,
                rol,
                "ELIMINÓ",
                codigo_eliminar,
                data[0],
                data[1],
                data[2]
            )

            limpiar_formulario()
            st.success("🗑️ Equipo eliminado correctamente")
            st.rerun()
