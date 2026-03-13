import pandas as pd
from db import conectar, generar_codigo_unico

# Leer el Excel y limpiar nombres de columnas
df = pd.read_excel("data/computadoras.xlsx")
df.columns = df.columns.str.strip()

conn = conectar()
c = conn.cursor()

for _, row in df.iterrows():
    nombre = str(row.get("Nombre del Dispositivo", "")).strip()
    serie = str(row.get("No. Serie", "")).strip()

    # Buscar si ya existe por nombre o serie
    c.execute("SELECT codigo FROM equipos WHERE nombre_dispositivo=? OR serie=?", (nombre, serie))
    existe = c.fetchone()

    if existe:
        # Actualizar si ya existe
        c.execute("""
            UPDATE equipos SET
                tipo='Computadoras',
                caracteristicas=?, ubicacion=?, responsable=?, marca=?, modelo=?,
                area=?, ip=?, mac=?, tipo_red=?, licencia_so=?, sistema_operativo=?,
                licencia_office=?, fecha_antivirus=?, cuenta_ingreso=?, cuenta_drive=?,
                contrasena=?, comentarios=?
            WHERE codigo=?
        """, (
            str(row.get("Caracteristicas/Estado del Equipo", "")),
            str(row.get("Ubicación fisica del equipo", "")),
            str(row.get("Responsable", "")),
            str(row.get("Marca", "")),
            str(row.get("Modelo", "")),
            str(row.get("Area", "")),
            str(row.get("Dirección IP", "")),
            str(row.get("Dirección MAC", "")),
            str(row.get("Tipo de Red", "")),
            str(row.get("Licencia SO", "")),
            str(row.get("Sistema Operativo", "")),
            str(row.get("Licencia Office Vigencia", "")),
            str(row.get("Fecha (renovación) Antivirus", "")),
            str(row.get("Cuenta de Ingreso", "")),
            str(row.get("Cuenta de Ingreso DRIVE", "")),
            str(row.get("Contraseña", "")),
            str(row.get("Comentarios", "")),
            existe[0]
        ))
    else:
        # Insertar nuevo con código único
        nuevo_codigo = generar_codigo_unico("Computadoras")
        c.execute("""
            INSERT INTO equipos (
                codigo, tipo, caracteristicas, nombre_dispositivo,
                ubicacion, responsable, marca, modelo, serie,
                area, ip, mac, tipo_red, licencia_so,
                sistema_operativo, licencia_office, fecha_antivirus,
                cuenta_ingreso, cuenta_drive, contrasena, comentarios
            ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
        """, (
            nuevo_codigo, "Computadoras",
            str(row.get("Caracteristicas/Estado del Equipo", "")),
            nombre,
            str(row.get("Ubicación fisica del equipo", "")),
            str(row.get("Responsable", "")),
            str(row.get("Marca", "")),
            str(row.get("Modelo", "")),
            serie,
            str(row.get("Area", "")),
            str(row.get("Dirección IP", "")),
            str(row.get("Dirección MAC", "")),
            str(row.get("Tipo de Red", "")),
            str(row.get("Licencia SO", "")),
            str(row.get("Sistema Operativo", "")),
            str(row.get("Licencia Office Vigencia", "")),
            str(row.get("Fecha (renovación) Antivirus", "")),
            str(row.get("Cuenta de Ingreso", "")),
            str(row.get("Cuenta de Ingreso DRIVE", "")),
            str(row.get("Contraseña", "")),
            str(row.get("Comentarios", ""))
        ))

conn.commit()
conn.close()

print("✅ Computadoras del Excel insertadas/actualizadas correctamente")
