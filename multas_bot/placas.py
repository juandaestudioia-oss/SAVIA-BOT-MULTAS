from playwright.sync_api import sync_playwright
import pandas as pd
from datetime import datetime
import os

# =====================================================
# CREAR CARPETAS DE SALIDA
# =====================================================
os.makedirs("reportes", exist_ok=True)
os.makedirs("capturas", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# =====================================================
# LISTADO DE PLACAS
# =====================================================
PLACAS = [
    "EQX298", "EQX300", "EQX303", "EQX304", "EQX308", 
    "EQX309", "EQX310", "EQX329", "EQX330", "EQX331", 
    "EQX332", "EQX336", "EQX337", "EQX338", "JTW208", 
    "JTW209", "LFQ746", "LKO387", "LKO391", "LKO392", 
    "NLW172", "VMU653", "VMU681"
]

# =====================================================
# PAGINAS A CONSULTAR
# =====================================================
PAGINAS = {
    "BELLO": "https://serviciosdigitales.movilidadavanzadabello.com.co/portal-servicios/#/public",
    "ITAGUI": "https://movilidad.transitoitagui.gov.co/portal-servicios/#/public",
    "SABANETA": "https://transitosabaneta.utsetsa.com/#/public",
    "RIONEGRO": "https://movilidad.rionegro.gov.co/portal-servicios/#/public",
    "MEDELLIN": "https://www.medellin.gov.co/portal-movilidad/#/public"
}

# =====================================================
# RESULTADOS
# =====================================================
resultados = []

# =====================================================
# FUNCION CONSULTAR (OPTIMIZADA CON EVIDENCIAS)
# =====================================================
def consultar_pagina(page, ciudad, url, placa):
    try:
        print(f"--> Consultando {ciudad}...")

        # 1. ABRIR WEB
        page.goto(url, timeout=60000)

        # 2. ESPERA DINÁMICA POR EL CAMPO DE TEXTO
        page.wait_for_selector("input", timeout=15000)

        # 3. CERRAR POPUPS
        try:
            page.keyboard.press("Escape")
            page.wait_for_timeout(500)
        except:
            pass

        # 4. ENCONTRAR E INGRESAR PLACA (Selector inteligente)
        input_placa = page.locator("input[placeholder*='placa' i], input[name*='placa' i], input[type='text']").first
        input_placa.click()
        input_placa.fill("")
        input_placa.fill(placa)

        # 5. CONSULTAR (Presionar Enter)
        page.keyboard.press("Enter")

        # 6. ESPERA DINÁMICA DE RESULTADOS
        # Espera dinámicamente hasta 12 segundos a que cambie la página o aparezca texto clave
        try:
            page.wait_for_selector(
                "text=no presenta, text=sin comparendos, text=no posee, text=comparendo, text=multa, text=pendiente, text=acuerdo, text=valor",
                timeout=12000
            )
        except:
            pass

        # 7. LEER TEXTO DEL RESULTADO
        texto = page.locator("body").inner_text().lower()

        # 8. VALIDAR RESULTADO
        if any(keyword in texto for keyword in ["no presenta", "sin comparendos", "no posee", "no registra"]):
            estado = "SIN MULTAS"
        elif any(keyword in texto for keyword in ["comparendo", "multa", "acuerdo de pago", "pendiente", "resolución"]):
            estado = "CON MULTAS"
            
            # =============================================
            # CAPTURA DE PANTALLA AUTOMÁTICA (EVIDENCIA)
            # =============================================
            nombre_imagen = f"capturas/{placa}_{ciudad}.png"
            page.screenshot(path=nombre_imagen, full_page=True)
            print(f"   [EVIDENCIA] Captura guardada: {nombre_imagen}")
        else:
            estado = "REVISAR"

        print(f"RESULTADO {ciudad}: {estado}")
        return estado

    except Exception as e:
        print(f"ERROR en {ciudad} para la placa {placa}: {e}")
        return "ERROR"

# =====================================================
# INICIAR PLAYWRIGHT
# =====================================================
with sync_playwright() as p:
    # slow_mo reducido a 300 para mayor agilidad sin ser bloqueados
    browser = p.chromium.launch(
        headless=False,
        slow_mo=300
    )

    # Configuración de contexto segura
    context = browser.new_context(
        ignore_https_errors=True,
        user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/115.0.0.0 Safari/537.36"
    )

    page = context.new_page()

    # Recorrer placas
    for placa in PLACAS:
        print("\n===================================")
        print(f"CONSULTANDO PLACA: {placa}")
        print("===================================\n")

        fila = {
            "PLACA": placa,
            "FECHA": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }

        # Consultar cada página municipal
        for ciudad, url in PAGINAS.items():
            resultado = consultar_pagina(page, ciudad, url, placa)
            fila[ciudad] = resultado

        resultados.append(fila)

    browser.close()

# =====================================================
# EXPORTAR EXCEL DE RESULTADOS
# =====================================================
df = pd.DataFrame(resultados)
archivo = f"reportes/reporte_multas_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
df.to_excel(archivo, index=False)

print("\n===================================")
print("CONSULTA FINALIZADA")
print("===================================")
print(df)
print("===================================")
print(f"EXCEL GENERADO: {archivo}")
print("===================================")