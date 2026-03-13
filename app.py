import streamlit as st
import base64
from db import crear_tablas, crear_admin, conectar, hash_pass
from equipos import seccion_equipos
from registros import seccion_registros
from usuarios import seccion_usuarios
from consumibles import seccion_consumibles

# ==================================================
# ================== CONFIG ========================
# ==================================================

st.set_page_config(page_title="Inventario TI", layout="wide")

# ==================================================
# ================== IMÁGENES ======================
# ==================================================

def get_base64(file_path):
    with open(file_path, "rb") as f:
        return base64.b64encode(f.read()).decode()

fondo_base64 = get_base64("assets/fondo.png")

# ==================================================
# ================== ESTILO GLOBAL =================
# ==================================================

st.markdown(
    f"""
    <style>
    html, body, [class*="css"] {{
        color: #1f2937 !important;
    }}

    .stApp {{
        background-image: url("data:image/png;base64,{fondo_base64}");
        background-size: cover;
        background-position: center;
        background-attachment: fixed;
    }}

    .block-container {{
        background-color: rgba(255, 255, 255, 0.97) !important;
        padding: 2rem;
        border-radius: 15px;
    }}

    header[data-testid="stHeader"] {{
        background-color: #cfe8f3 !important;
    }}

    section[data-testid="stSidebar"] {{
        background-color: #eaf4fb !important;
    }}

    section[data-testid="stSidebar"] * {{
        color: #0b3d91 !important;
        font-weight: 500;
    }}

    h1, h2, h3, h4 {{
        color: #0b3d91 !important;
    }}
    </style>
    """,
    unsafe_allow_html=True
)

# ==================================================
# ================== BASE DE DATOS =================
# ==================================================

crear_tablas()
crear_admin()

# ==================================================
# ================== SESIÓN ========================
# ==================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.usuario = ""
    st.session_state.rol = ""

# ==================================================
# ================== LOGIN =========================
# ==================================================

if not st.session_state.logged_in:

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.image("assets/logo.webp", width=200)
        st.markdown("### 🔐 Iniciar Sesión")

        with st.form("login_form"):
            u = st.text_input("Usuario", key="login_user")
            p = st.text_input("Contraseña", type="password", key="login_pass")
            ok = st.form_submit_button("Entrar")

        if ok:
            conn = conectar()
            c = conn.cursor()
            c.execute(
                "SELECT rol FROM usuarios WHERE usuario=? AND password=?",
                (u, hash_pass(p))
            )
            r = c.fetchone()
            conn.close()

            if r:
                st.session_state.logged_in = True
                st.session_state.usuario = u
                st.session_state.rol = r[0]
                st.rerun()
            else:
                st.error("Credenciales incorrectas")

    st.stop()

usuario = st.session_state.usuario
rol = st.session_state.rol

# ==================================================
# ================== SIDEBAR =======================
# ==================================================

st.sidebar.image("assets/logo.webp", width=150)
st.sidebar.markdown("---")
st.sidebar.success(f"{usuario} ({rol})")

if st.sidebar.button("Cerrar sesión", key="logout_button"):
    st.session_state.logged_in = False
    st.session_state.usuario = ""
    st.session_state.rol = ""
    st.rerun()

# ==================================================
# ================= MENÚ SUPERIOR ==================
# ==================================================

menu_principal = ["DISPOSITIVOS", "CONSUMIBLES", "REGISTROS"]

if rol == "Administrador":
    menu_principal.append("USUARIOS")

menu_seleccionado = st.radio(
    "",
    menu_principal,
    horizontal=True,
    key="menu_principal"
)

st.markdown("---")

# ==================================================
# ================= CONTENIDO ======================
# ==================================================

# ================= DISPOSITIVOS ===================
if menu_seleccionado == "DISPOSITIVOS":

    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT nombre FROM tipos_dispositivos ORDER BY nombre")
    tipos = [t[0] for t in c.fetchall()]
    conn.close()

    opciones_sidebar = tipos + ["Administrar dispositivos"]

    opcion_dispositivo = st.sidebar.radio(
        "Categorías",
        opciones_sidebar,
        key="radio_dispositivos"
    )

    if opcion_dispositivo == "Administrar dispositivos":
        seccion_equipos("ADMINISTRAR_TIPOS", usuario, rol)
    else:
        seccion_equipos(opcion_dispositivo, usuario, rol)

# ================= CONSUMIBLES ===================
elif menu_seleccionado == "CONSUMIBLES":

    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT nombre FROM tipos_consumibles ORDER BY nombre")
    tipos = [t[0] for t in c.fetchall()]
    conn.close()

    opciones_sidebar = tipos + ["Administrar consumibles"]

    opcion_consumible = st.sidebar.radio(
        "Categorías",
        opciones_sidebar,
        key="radio_consumibles"
    )

    if opcion_consumible == "Administrar consumibles":
        seccion_consumibles("ADMINISTRAR_TIPOS_CONSUMIBLES", usuario, rol)
    else:
        seccion_consumibles(opcion_consumible, usuario, rol)

# ================= REGISTROS ===================
elif menu_seleccionado == "REGISTROS":

    if rol == "Administrador":
        opcion_registro = st.sidebar.radio(
            "Opciones",
            ["📄 Registros Operadores", "🧾 Registros Admin"],
            key="radio_registros"
        )
    else:
        opcion_registro = "📄 Mis Registros"

    seccion_registros(usuario, rol, opcion_registro)

# ================= USUARIOS ===================
elif menu_seleccionado == "USUARIOS" and rol == "Administrador":

    opcion_usuario = st.sidebar.radio(
        "Opciones",
        ["Ver usuarios", "Registrar usuario", "Editar usuario", "Eliminar usuario"],
        key="radio_usuarios"
    )

    seccion_usuarios(opcion_usuario, usuario, rol)
