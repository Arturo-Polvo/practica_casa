import streamlit as st
import pandas as pd
from db import conectar, hash_pass, registrar_accion, generar_codigo_tipo

def seccion_usuarios(opcion, usuario_actual=None, rol_actual=None):

    st.header("👥 Gestión de Usuarios")

    conn = conectar()

    # ==================================================
    # REGISTRAR USUARIO
    # ==================================================
    if opcion == "Registrar usuario":

        st.subheader("➕ Registrar nuevo usuario")

        with st.form("crear_usuario_form"):
            usuario = st.text_input("Usuario", key="nuevo_usuario")
            password = st.text_input("Contraseña", type="password", key="nuevo_pass")
            rol = st.selectbox("Rol", ["Operador", "Administrador"])
            guardar = st.form_submit_button("Crear usuario")

        if guardar:
            usuario = usuario.strip()

            if usuario == "" or password.strip() == "":
                st.warning("⚠️ Todos los campos son obligatorios")
            else:
                cursor = conn.cursor()
                cursor.execute("SELECT id FROM usuarios WHERE usuario=?", (usuario,))
                existe = cursor.fetchone()

                if existe:
                    st.error("⚠️ El usuario ya existe")
                else:
                    conn.execute(
                        "INSERT INTO usuarios (usuario, password, rol) VALUES (?, ?, ?)",
                        (usuario, hash_pass(password), rol)
                    )
                    conn.commit()

                    # Generar código único para la acción
                    codigo_accion = generar_codigo_tipo("usuarios", "USU")

                    registrar_accion(
                        usuario_actual,
                        rol_actual,
                        "CREÓ USUARIO",
                        codigo_accion,
                        usuario,
                        "",
                        ""
                    )

                    st.success(f"✅ {rol} creado correctamente")
                    st.rerun()

    # ==================================================
    # EDITAR USUARIO
    # ==================================================
    elif opcion == "Editar usuario":

        st.subheader("✏ Editar usuario")

        df_usuarios = pd.read_sql(
            "SELECT id, usuario, rol FROM usuarios ORDER BY rol, usuario",
            conn
        )

        if not df_usuarios.empty:

            usuario_seleccionado = st.selectbox(
                "Seleccionar usuario",
                df_usuarios["usuario"],
                key="usuario_editar"
            )

            nueva_password = st.text_input(
                "Nueva contraseña",
                type="password",
                key="nueva_pass_edit"
            )

            if st.button("Actualizar contraseña", key="btn_actualizar_pass"):
                if nueva_password.strip() == "":
                    st.warning("⚠️ La contraseña no puede estar vacía")
                else:
                    conn.execute(
                        "UPDATE usuarios SET password=? WHERE usuario=?",
                        (hash_pass(nueva_password), usuario_seleccionado)
                    )
                    conn.commit()

                    codigo_accion = generar_codigo_tipo("usuarios", "USU")

                    registrar_accion(
                        usuario_actual,
                        rol_actual,
                        "EDITÓ USUARIO",
                        codigo_accion,
                        usuario_seleccionado,
                        "",
                        ""
                    )

                    st.success("✅ Contraseña actualizada correctamente")
                    st.rerun()

        else:
            st.info("No hay usuarios registrados")

    # ==================================================
    # ELIMINAR USUARIO
    # ==================================================
    elif opcion == "Eliminar usuario":

        st.subheader("🗑 Eliminar usuario")

        df_usuarios = pd.read_sql(
            "SELECT id, usuario, rol FROM usuarios ORDER BY rol, usuario",
            conn
        )

        if not df_usuarios.empty:

            usuario_seleccionado = st.selectbox(
                "Seleccionar usuario a eliminar",
                df_usuarios["usuario"],
                key="usuario_eliminar"
            )

            # 🚫 Evitar que el admin se elimine a sí mismo
            if usuario_seleccionado == usuario_actual:
                st.warning("⚠️ No puedes eliminar tu propio usuario")
            else:
                confirmar = st.checkbox("Confirmar eliminación")

                if st.button("Eliminar usuario", key="btn_eliminar_usuario"):
                    if confirmar:
                        conn.execute(
                            "DELETE FROM usuarios WHERE usuario=?",
                            (usuario_seleccionado,)
                        )
                        conn.commit()

                        codigo_accion = generar_codigo_tipo("usuarios", "USU")

                        registrar_accion(
                            usuario_actual,
                            rol_actual,
                            "ELIMINÓ USUARIO",
                            codigo_accion,
                            usuario_seleccionado,
                            "",
                            ""
                        )

                        st.success("✅ Usuario eliminado correctamente")
                        st.rerun()
                    else:
                        st.warning("⚠️ Debes confirmar la eliminación")

        else:
            st.info("No hay usuarios registrados")

    # ==================================================
    # VER USUARIOS
    # ==================================================
    elif opcion == "Ver usuarios":

        st.subheader("📋 Usuarios registrados")

        df = pd.read_sql(
            "SELECT id, usuario, rol FROM usuarios ORDER BY rol, usuario",
            conn
        )

        if df.empty:
            st.info("No hay usuarios registrados")
        else:
            st.dataframe(df, use_container_width=True)

    conn.close()
