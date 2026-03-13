import pandas as pd
from db import conectar

# Leer el Excel y limpiar nombres de columnas
df = pd.read_excel("data/computadoras.xlsx")
df.columns = df.columns.str.strip()

conn = conectar()
c = conn.cursor()

# 1. Borrar todas las computadoras existentes
c.execute("DELETE FROM equipos WHERE tipo='Computadoras'")
conn.commit()

# 2. Insertar todas las computadoras del Excel con códigos únicos basados en el índice
for i, row in df.iterrows():
    nuevo_codigo = f"COM-{str(i+1).zfill(4)}"  # genera COM-0001, COM-0002, etc.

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
        str(row.get("Nombre del Dispositivo", "")),
        str(row.get("Ubicación fisica del equipo", "")),
        str(row.get("Responsable", "")),
        str(row.get("Marca", "")),
        str(row.get("Modelo", "")),
        str(row.get("No. Serie", "")),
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

print("✅ Se borraron las computadoras anteriores y se insertaron todas las del Excel con códigos nuevos")
