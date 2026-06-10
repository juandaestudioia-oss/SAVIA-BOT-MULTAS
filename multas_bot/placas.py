from playwright.sync_api import sync_playwright
import pandas as pd
from datetime import datetime
import os

# =====================================================
# CREAR CARPETAS
# =====================================================

os.makedirs("reportes", exist_ok=True)
os.makedirs("capturas", exist_ok=True)
os.makedirs("logs", exist_ok=True)

# =====================================================
# PLACAS
# =====================================================

PLACAS = [

    "EQX298",
    "EQX300",
    "EQX303",
    "EQX304",
    "EQX308",
    "EQX309",
    "EQX310",
    "EQX329",
    "EQX330",
    "EQX331",
    "EQX332",
    "EQX336",
    "EQX337",
    "EQX338",
    "JTW208",
    "JTW209",
    "LFQ746",
    "LKO387",
    "LKO391",
    "LKO392",
    "NLW172",
    "VMU653",
    "VMU681"

]

# =====================================================
# PAGINAS
# =====================================================

PAGINAS = {

    "BELLO":
    "https://serviciosdigitales.movilidadavanzadabello.com.co/portal-servicios/#/public",

    "ITAGUI":
    "https://movilidad.transitoitagui.gov.co/portal-servicios/#/public",

    "SABANETA":
    "https://transitosabaneta.utsetsa.com/#/public",

    "RIONEGRO":
    "https://movilidad.rionegro.gov.co/portal-servicios/#/public",

    "MEDELLIN":
    "https://www.medellin.gov.co/portal-movilidad/#/public"
}

# =====================================================
# RESULTADOS
# =====================================================

resultados = []

# =====================================================
# FUNCION CONSULTAR
# =====================================================

def consultar_pagina(page, ciudad, url, placa):

    try:

        print(f"--> Consultando {ciudad}")

        # =================================================
        # ABRIR WEB
        # =================================================

        page.goto(
            url,
            timeout=120000
        )

        page.wait_for_timeout(4000)

        # =================================================
        # CERRAR POPUPS
        # =================================================

        try:
            page.keyboard.press("Escape")
            page.wait_for_timeout(1000)
        except:
            pass

        # =================================================
        # BUSCAR INPUT
        # =================================================

        input_placa = page.locator("input").first

        input_placa.click()

        input_placa.fill("")

        input_placa.fill(placa)

        page.wait_for_timeout(1000)

        # =================================================
        # CONSULTAR
        # =================================================

        page.keyboard.press("Enter")

        page.wait_for_timeout(5000)

        # =================================================
        # LEER TEXTO
        # =================================================

        texto = page.locator("body").inner_text().lower()

        # =================================================
        # VALIDAR RESULTADO
        # =================================================

        if (
            "no presenta" in texto
            or "sin multas" in texto
            or "no posee" in texto
        ):

            estado = "SIN MULTAS"

        elif (
            "comparendo" in texto
            or "multa" in texto
            or "acuerdo de pago" in texto
            or "pendiente" in texto
        ):

            estado = "CON MULTAS"

            # =============================================
            # SCREENSHOT AUTOMATICO
            # =============================================

            nombre_imagen = (
                f"capturas/{placa}_{ciudad}.png"
            )

            page.screenshot(
                path=nombre_imagen,
                full_page=True
            )

        else:

            estado = "REVISAR"

        print(f"RESULTADO {ciudad}: {estado}")

        return estado

    except Exception as e:

        print(f"ERROR {ciudad}:")
        print(e)

        return "ERROR"

# =====================================================
# INICIAR PLAYWRIGHT
# =====================================================

with sync_playwright() as p:

    browser = p.chromium.launch(

        headless=False,

        slow_mo=500

    )

    # =================================================
    # IGNORAR HTTPS
    # =================================================

    context = browser.new_context(

        ignore_https_errors=True

    )

    page = context.new_page()

    # =================================================
    # RECORRER PLACAS
    # =================================================

    for placa in PLACAS:

        print("\n===================================")
        print(f"CONSULTANDO PLACA: {placa}")
        print("===================================\n")

        fila = {

            "PLACA": placa,

            "FECHA":
            datetime.now().strftime(
                "%Y-%m-%d %H:%M:%S"
            )
        }

        # =================================================
        # CONSULTAR CADA PAGINA
        # =================================================

        for ciudad, url in PAGINAS.items():

            resultado = consultar_pagina(

                page,
                ciudad,
                url,
                placa

            )

            fila[ciudad] = resultado

        resultados.append(fila)

    browser.close()

# =====================================================
# CREAR DATAFRAME
# =====================================================

df = pd.DataFrame(resultados)

# =====================================================
# ARCHIVO EXCEL
# =====================================================

archivo = (

    "reportes/"
    f"reporte_multas_"
    f"{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

)

# =====================================================
# EXPORTAR EXCEL
# =====================================================

df.to_excel(

    archivo,

    index=False

)

# =====================================================
# FINAL
# =====================================================

print("\n===================================")
print("CONSULTA FINALIZADA")
print("===================================")

print(df)

print("===================================")
print(f"EXCEL: {archivo}")
print("===================================")