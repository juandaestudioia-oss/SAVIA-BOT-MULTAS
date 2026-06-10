from playwright.sync_api import sync_playwright
import pandas as pd
from datetime import datetime
import os

# =====================================================
# CREAR CARPETA REPORTES
# =====================================================
os.makedirs("reportes", exist_ok=True)

# =====================================================
# PLACAS
# =====================================================
PLACAS = [
    "EQX298", "EQX300", "EQX303", "EQX304", "EQX308", 
    "EQX309", "EQX310", "EQX329", "EQX330", "EQX331", 
    "EQX332", "EQX336", "EQX337", "EQX338", "JTW208", 
    "JTW209", "LFQ746", "LKO387", "LKO391", "LKO392", 
    "NLW172", "VMU653", "VMU681"
]

# =====================================================
# WEBS A CONSULTAR
# =====================================================
SITIOS = {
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
# FUNCION CONSULTAR (OPTIMIZADA CON ESPERAS DINÁMICAS)
# =====================================================
def consultar_web(page, url, placa):
    try:
        # 1. ABRIR WEB
        # timeout reducido a 60 segundos (el portal suele responder antes)
        page.goto(url, timeout=60000)

        # 2. ESPERA DINÁMICA POR EL CAMPO DE TEXTO (Evita wait_for_timeout fijo)
        # Espera que aparezca el input de placa en pantalla de forma dinámica
        page.wait_for_selector("input", timeout=15000)

        # 3. CERRAR POPUPS (Presionar Escape)
        try:
            page.keyboard.press("Escape")
            page.wait_for_timeout(500)
        except:
            pass

        # 4. BUSCAR E INGRESAR PLACA (Selector más específico)
        # Intentamos buscar selectores que apunten a campos de placa, o usamos el primero por descarte
        input_placa = page.locator("input[placeholder*='placa' i], input[name*='placa' i], input[type='text']").first
        input_placa.click()
        input_placa.fill("")
        input_placa.fill(placa)

        # 5. CONSULTAR (Presionar Enter)
        page.keyboard.press("Enter")

        # 6. ESPERA DINÁMICA DE RESULTADOS (Clave para la velocidad)
        # En vez de esperar 7 segundos fijos, esperamos a que aparezca algún texto clave en la pantalla.
        # Si la web responde en 0.5s, continúa en 0.5s. Si tarda, espera hasta 12s.
        try:
            page.wait_for_selector(
                "text=no presenta, text=sin comparendos, text=no posee, text=comparendo, text=multa, text=pendiente, text=acuerdo, text=valor",
                timeout=12000
            )
        except:
            # Si no aparece ninguno en 12s, continuamos para leer lo que haya cargado (por si acaso)
            pass

        # 7. LEER RESULTADO
        texto = page.locator("body").inner_text().lower()

        # 8. VALIDAR RESULTADO
        if any(keyword in texto for keyword in ["no presenta", "sin comparendos", "no posee", "no registra"]):
            return "SIN MULTAS"
        elif any(keyword in texto for keyword in ["comparendo", "multa", "acuerdo de pago", "pendiente", "resolución"]):
            return "CON MULTAS"
        else:
            return "REVISAR"

    except Exception as e:
        print(f"ERROR al consultar placa {placa}: {e}")
        return "ERROR"

# =====================================================
# EJECUCIÓN CON PLAYWRIGHT
# =====================================================
with sync_playwright() as p:
    # Se puede cambiar headless=True para ejecutar en segundo plano sin abrir ventanas
    browser = p.chromium.launch(
        headless=False,
        slow_mo=300  # Reducido de 1000 a 300 para mayor velocidad sin perder estabilidad
    )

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

        # Consultar cada sitio
        for nombre_sitio, url in SITIOS.items():
            print(f"--> Consultando {nombre_sitio}...")
            resultado = consultar_web(page, url, placa)
            print(f"RESULTADO {nombre_sitio}: {resultado}")
            fila[nombre_sitio] = resultado

        resultados.append(fila)

    browser.close()

# =====================================================
# CREAR EXCEL DE REPORTES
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