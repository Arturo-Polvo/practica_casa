import sqlite3
import hashlib
import os
from datetime import datetime

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_NAME = os.path.join(BASE_DIR, "database.db")

# ---------------- CONEXIÓN ----------------
def conectar():
    return sqlite3.connect(DB_NAME, check_same_thread=False)

# ---------------- HASH ----------------
def hash_pass(p):
    return hashlib.sha256(p.encode()).hexdigest()

# ---------------- CREAR TABLAS ----------------
def crear_tablas():
    conn = conectar()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT UNIQUE,
            password TEXT,
            rol TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS equipos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE,
            tipo TEXT,
            caracteristicas TEXT,
            nombre_dispositivo TEXT,
            ubicacion TEXT,
            responsable TEXT,
            marca TEXT,
            modelo TEXT,
            serie TEXT,
            area TEXT,
            ip TEXT,
            mac TEXT,
            tipo_red TEXT,
            licencia_so TEXT,
            sistema_operativo TEXT,
            licencia_office TEXT,
            fecha_antivirus TEXT,
            cuenta_ingreso TEXT,
            cuenta_drive TEXT,
            contrasena TEXT,
            comentarios TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS registros (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            usuario TEXT,
            rol TEXT,
            accion TEXT,
            codigo TEXT,
            nombre_dispositivo TEXT,
            responsable TEXT,
            area TEXT,
            fecha TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS consumibles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT,
            tipo TEXT,
            nombre TEXT,
            descripcion TEXT,
            marca TEXT,
            modelo TEXT,
            cantidad INTEGER,
            ubicacion TEXT,
            responsable TEXT,
            comentarios TEXT
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tipos_dispositivos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE,
            nombre TEXT UNIQUE
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS tipos_consumibles (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            codigo TEXT UNIQUE,
            nombre TEXT UNIQUE
        )
    """)

    conn.commit()
    conn.close()


# 🔥 NUEVO: asegurar columna codigo si la BD ya existía
def asegurar_columnas_tipos():
    conn = conectar()
    c = conn.cursor()

    c.execute("PRAGMA table_info(tipos_dispositivos)")
    columnas = [col[1] for col in c.fetchall()]
    if "codigo" not in columnas:
        c.execute("ALTER TABLE tipos_dispositivos ADD COLUMN codigo TEXT")

    c.execute("PRAGMA table_info(tipos_consumibles)")
    columnas = [col[1] for col in c.fetchall()]
    if "codigo" not in columnas:
        c.execute("ALTER TABLE tipos_consumibles ADD COLUMN codigo TEXT")

    conn.commit()
    conn.close()


# 🔥 NUEVO: generar código automático para tipos
def generar_codigo_tipo(tabla, prefijo):
    conn = conectar()
    c = conn.cursor()

    numero = 1
    while True:
        codigo = f"{prefijo}-{numero:03d}"
        c.execute(f"SELECT 1 FROM {tabla} WHERE codigo=?", (codigo,))
        if not c.fetchone():
            break
        numero += 1

    conn.close()
    return codigo

# ---------------- TIPOS DISPOSITIVOS ----------------
def obtener_tipos_dispositivos():
    conn = conectar()
    c = conn.cursor()
    # Ordenar por id para respetar el orden de inserción
    c.execute("SELECT codigo, nombre FROM tipos_dispositivos ORDER BY id")
    tipos = c.fetchall()
    conn.close()

    # Reordenar: "Otros" siempre antes de "Administrar dispositivos"
    otros = [t for t in tipos if t[1] == "Otros"]
    admin = [("ADMIN", "Administrar dispositivos")]
    restantes = [t for t in tipos if t[1] != "Otros"]

    return restantes + otros + admin


def agregar_tipo_dispositivo(nombre, usuario=None, rol=None):
    conn = conectar()
    c = conn.cursor()
    try:
        codigo = generar_codigo_tipo("tipos_dispositivos", "TD")

        c.execute(
            "INSERT INTO tipos_dispositivos (codigo, nombre) VALUES (?,?)",
            (codigo, nombre)
        )
        conn.commit()

        if usuario and rol:
            registrar_accion(
                usuario,
                rol,
                f"Agregó tipo de dispositivo: {nombre} ({codigo})",
                codigo,
                nombre,
                "",
                ""
            )

    except sqlite3.IntegrityError:
        pass

    conn.close()


def eliminar_tipo_dispositivo(codigo, usuario=None, rol=None):
    conn = conectar()
    c = conn.cursor()

    # obtener nombre antes de borrar
    c.execute("SELECT nombre FROM tipos_dispositivos WHERE codigo=?", (codigo,))
    fila = c.fetchone()
    nombre = fila[0] if fila else ""

    c.execute("DELETE FROM equipos WHERE tipo=?", (nombre,))
    c.execute("DELETE FROM tipos_dispositivos WHERE codigo=?", (codigo,))
    conn.commit()

    if usuario and rol:
        registrar_accion(
            usuario,
            rol,
            f"Eliminó tipo de dispositivo: {nombre}",
            codigo,
            nombre,
            "",
            ""
        )

    conn.close()


# ---------------- TIPOS CONSUMIBLES ----------------
def obtener_tipos_consumibles():
    conn = conectar()
    c = conn.cursor()
    c.execute("SELECT codigo, nombre FROM tipos_consumibles ORDER BY nombre")
    tipos = c.fetchall()
    conn.close()
    return tipos


def agregar_tipo_consumible(nombre, usuario=None, rol=None):
    conn = conectar()
    c = conn.cursor()
    try:
        codigo = generar_codigo_tipo("tipos_consumibles", "TC")

        c.execute(
            "INSERT INTO tipos_consumibles (codigo, nombre) VALUES (?,?)",
            (codigo, nombre)
        )
        conn.commit()

        if usuario and rol:
            registrar_accion(
                usuario,
                rol,
                f"Agregó tipo de consumible: {nombre} ({codigo})",
                codigo,
                nombre,
                "",
                ""
            )

    except sqlite3.IntegrityError:
        pass

    conn.close()


def eliminar_tipo_consumible(codigo, usuario=None, rol=None):
    conn = conectar()
    c = conn.cursor()

    # obtener nombre antes de borrar
    c.execute("SELECT nombre FROM tipos_consumibles WHERE codigo=?", (codigo,))
    fila = c.fetchone()
    nombre = fila[0] if fila else ""

    c.execute("DELETE FROM consumibles WHERE tipo=?", (nombre,))
    c.execute("DELETE FROM tipos_consumibles WHERE codigo=?", (codigo,))
    conn.commit()

    if usuario and rol:
        registrar_accion(
            usuario,
            rol,
            f"Eliminó tipo de consumible: {nombre}",
            codigo,
            nombre,
            "",
            ""
        )

    conn.close()

# ---------------- PREFIJOS EQUIPOS ----------------
def obtener_prefijo(tipo):
    prefijos = {
        "Computadoras": "COM",
        "Impresoras": "IMP",
        "Telefonos": "TEL",
        "Modems": "MOD",
        "Celulares": "CEL",
        "Tablets": "TAB",
        "Televisiones": "TV",
        "Otros": "OTR"
    }
    return prefijos.get(tipo, tipo[:3].upper())


# ---------------- GENERAR CÓDIGO EQUIPO ----------------
def generar_codigo_unico(tipo):
    conn = conectar()
    c = conn.cursor()

    prefijo = obtener_prefijo(tipo)

    # Buscar todos los códigos existentes para ese tipo
    c.execute("SELECT codigo FROM equipos WHERE tipo=?", (tipo,))
    codigos = [fila[0] for fila in c.fetchall()]

    conn.close()

    # Extraer el número más alto ya usado
    max_num = 0
    for codigo in codigos:
        try:
            num = int(codigo.split("-")[1])
            if num > max_num:
                max_num = num
        except:
            continue

    nuevo_numero = max_num + 1
    return f"{prefijo}-{str(nuevo_numero).zfill(4)}"

# ---------------- GENERAR CÓDIGO CONSUMIBLE ----------------
def generar_codigo_consumible(tipo):
    conn = conectar()
    c = conn.cursor()

    c.execute("""
        SELECT codigo
        FROM consumibles
        WHERE tipo=?
        ORDER BY id DESC
        LIMIT 1
    """, (tipo,))

    ultimo = c.fetchone()
    conn.close()

    if ultimo:
        try:
            numero = int(ultimo[0].split("-")[-1]) + 1
        except:
            numero = 1
    else:
        numero = 1

    return f"{tipo[:3].upper()}-{numero:03d}"


# ---------------- REGISTRAR ACCIÓN ----------------
def registrar_accion(usuario, rol, accion, codigo, nombre, responsable, area):
    conn = conectar()
    c = conn.cursor()

    c.execute("""
        INSERT INTO registros (
            usuario, rol, accion, codigo,
                        nombre_dispositivo, responsable, area, fecha
        ) VALUES (?,?,?,?,?,?,?,?)
    """, (
        usuario,
        rol,
        accion,
        codigo,
        nombre,
        responsable,
        area,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    conn.commit()
    conn.close()


# ---------------- ELIMINAR REGISTRO MANUAL ----------------
def eliminar_registro_manual(codigo, rol_usuario):
    if rol_usuario != "Administrador":
        return False

    conn = conectar()
    c = conn.cursor()
    c.execute("DELETE FROM registros WHERE codigo=?", (codigo,))
    conn.commit()
    conn.close()
    return True

# ---------------- ASIGNAR CÓDIGOS A REGISTROS EXISTENTES ----------------
def asignar_codigos_existentes():
    conn = conectar()
    c = conn.cursor()

    # Asignar códigos a tipos de dispositivos existentes
    c.execute("SELECT id, codigo FROM tipos_dispositivos ORDER BY id")
    dispositivos = c.fetchall()
    contador = 1
    for id_, codigo in dispositivos:
        if not codigo or codigo.strip() == "":
            nuevo_codigo = f"TD-{contador:03d}"
            c.execute("UPDATE tipos_dispositivos SET codigo=? WHERE id=?", (nuevo_codigo, id_))
            contador += 1

    # Asignar códigos a tipos de consumibles existentes
    c.execute("SELECT id, codigo FROM tipos_consumibles ORDER BY id")
    consumibles = c.fetchall()
    contador = 1
    for id_, codigo in consumibles:
        if not codigo or codigo.strip() == "":
            nuevo_codigo = f"TC-{contador:03d}"
            c.execute("UPDATE tipos_consumibles SET codigo=? WHERE id=?", (nuevo_codigo, id_))
            contador += 1

    conn.commit()
    conn.close()


# ---------------- ADMIN POR DEFECTO ----------------
def crear_admin():
    conn = conectar()
    c = conn.cursor()

    c.execute("SELECT * FROM usuarios WHERE rol='Administrador'")
    if not c.fetchone():
        c.execute(
            "INSERT INTO usuarios VALUES (NULL,?,?,?)",
            ("admin", hash_pass("admin123"), "Administrador")
        )
        conn.commit()

    conn.close()


# ---------------- AUTO-INICIALIZACIÓN ----------------
crear_tablas()
asegurar_columnas_tipos()   # 🔥 importante para no borrar datos existentes
asignar_codigos_existentes()  # 🔥 asigna códigos a registros antiguos
crear_admin()
