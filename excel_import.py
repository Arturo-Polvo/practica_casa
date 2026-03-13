import pandas as pd
from db import conectar, obtener_prefijo

def detectar_tipo(nombre, marca, caracteristicas):
    n = str(nombre).lower()
    m = str(marca).lower()
    c = str(caracteristicas).lower()

    if any(x in m for x in ["lenovo","dell","huawei","acer","hp","ghia","benq"]):
        return "Computadoras"
    if any(x in m for x in ["epson","tsc","sharp","canon"]) or "impresora" in c:
        return "Impresoras"
    if "modem" in c:
        return "Modems"
    if "android 13" in m:
        return "Tablets"
    if "telefono" in n or "telefono" in c:
        return "Telefonos"
    if "pantalla" in c:
        return "Televisiones"
    return "Otros"

def importar_excel(ruta="data/equipos.xlsx"):
    df = pd.read_excel(ruta)
    conn = conectar()
    c = conn.cursor()

    contadores = {}
    for tipo,cod in c.execute("SELECT tipo,codigo FROM equipos"):
        num = int(cod.split("-")[1])
        contadores[tipo] = max(contadores.get(tipo,0),num)

    for _,r in df.iterrows():
        tipo = detectar_tipo(
            r.get("Nombre del Dispositivo",""),
            r.get("Marca",""),
            r.get("Caracteristicas/Estado del Equipo","")
        )
        contadores[tipo] = contadores.get(tipo,0)+1
        codigo = f"{obtener_prefijo(tipo)}-{contadores[tipo]:04d}"

        c.execute("""
        INSERT INTO equipos VALUES (
            NULL,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?
        )
        """,(
            codigo,tipo,
            r.get("Caracteristicas/Estado del Equipo",""),
            r.get("Nombre del Dispositivo",""),
            r.get("Ubicación fisica del equipo",""),
            r.get("Responsable",""),
            r.get("Marca",""),
            r.get("Modelo",""),
            r.get("No. Serie",""),
            r.get("Area",""),
            r.get("Dirección IP",""),
            r.get("Dirección MAC",""),
            r.get("Tipo de Red",""),
            r.get("Licencia SO",""),
            r.get("Sistema Operativo",""),
            r.get("Licencia Office Vigencia",""),
            str(r.get("Fecha (renovación) Antivirus","")),
            r.get("Cuenta de Ingreso",""),
            r.get("Cuenta de Ingreso DRIVE",""),
            r.get("Contraseña",""),
            r.get("Comentarios","")
        ))

    conn.commit()
    conn.close()
