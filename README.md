# SAVIA: Bot de Consulta Automatizada de Multas de Tránsito 🚗💨

Este proyecto es una herramienta de automatización basada en **Python** y **Playwright** diseñada para consultar el estado de cuentas de multas y comparendos de tránsito para un listado de placas vehiculares. Realiza búsquedas automáticas en los portales oficiales de movilidad de cinco municipios de Antioquia (Colombia): **Bello, Itagüí, Sabaneta, Rionegro y Medellín**.

El bot genera reportes consolidados en formato Excel e incluso toma capturas de pantalla automáticas como evidencia en caso de que un vehículo presente infracciones.

---

## 📋 Características Principales

- **Consulta Multisitio:** Integra consultas en 5 portales municipales de tránsito que comparten la misma plataforma base.
- **Procesamiento por Lotes:** Permite procesar de manera consecutiva un listado de múltiples placas de vehículos.
- **Generación de Reportes:** Exporta los resultados tabulados a un archivo Excel (`.xlsx`) organizado por placa, fecha de consulta y el estado en cada municipio.
- **Evidencia Gráfica:** Toma capturas de pantalla automáticas de la página web cuando detecta que una placa posee multas (implementado en `placas.py`).
- **Control de Excepciones:** Ignora errores de certificados SSL (comunes en sitios web gubernamentales) y maneja caídas de servidores individuales sin detener el proceso completo.

---

## 🛠️ Tecnologías Utilizadas

- **Python 3.8+**: Lenguaje de programación base.
- **Playwright (Python)**: Biblioteca moderna para la automatización y control de navegadores web (Chromium).
- **Pandas**: Para la estructuración de datos y generación de los reportes tabulados.
- **Openpyxl**: Motor utilizado por Pandas para la escritura de archivos Excel.

---

## 📂 Estructura del Proyecto

La estructura del proyecto es la siguiente:

```text
PROYECTO FINAL/
│
├── multas_bot/
│   ├── consultar_multas.py    # Script principal de consulta secuencial.
│   └── placas.py/
│       └── placas.py          # Script con captura de evidencia gráfica ante multas.
│
├── reportes/                  # Carpeta auto-generada donde se guardan los reportes Excel (.xlsx).
├── capturas/                  # Carpeta auto-generada donde se guardan las evidencias (.png).
├── .gitignore                 # Archivo para excluir cachés y reportes temporales de Git.
└── README.md                  # Documentación del proyecto (este archivo).
```

---

## 🚀 Requisitos e Instalación

Sigue estos pasos para configurar el entorno de ejecución en tu máquina local:

### 1. Clonar el repositorio
Si ya subiste el proyecto a GitHub, puedes clonarlo usando:
```bash
git clone <URL_DE_TU_REPOSITORIO>
cd PROYECTO-FINAL
```

### 2. Crear y activar un entorno virtual (Recomendado)
Para evitar conflictos con otras librerías de Python instaladas en tu sistema:

*   **En Windows:**
    ```bash
    python -m venv .venv
    .venv\Scripts\activate
    ```
*   **En macOS/Linux:**
    ```bash
    python3 -m venv .venv
    source .venv/bin/activate
    ```

### 3. Instalar las dependencias necesarias
Instala las librerías de Python requeridas:
```bash
pip install playwright pandas openpyxl
```

### 4. Instalar los navegadores de Playwright
Playwright requiere descargar los navegadores específicos que utiliza para automatizar:
```bash
playwright install chromium
```

---

## 💻 Modo de Uso

Para ejecutar el bot de consultas, utiliza la consola de comandos:

1. Asegúrate de estar en la carpeta raíz del proyecto y tener el entorno virtual activo.
2. Ejecuta uno de los scripts. Por ejemplo, para ejecutar el script que incluye capturas de pantalla automáticas:
   ```bash
   python multas_bot/placas.py/placas.py
   ```
3. El navegador Chromium se abrirá de manera visible (`headless=False`) y comenzará a realizar las búsquedas para cada placa en los municipios indicados.
4. Al finalizar la ejecución:
   - Se imprimirá una tabla resumen en la consola.
   - Se creará un reporte en Excel dentro de la carpeta `reportes/` con el nombre `reporte_multas_AAAAMMDD_HHMMSS.xlsx`.
   - Si se detectan comparendos pendientes, se guardarán capturas de pantalla en la carpeta `capturas/` con el formato `PLACA_MUNICIPIO.png`.

---

## 📊 Estados de Respuesta del Bot

El script analiza el texto de respuesta del cuerpo de las páginas y clasifica el resultado de cada vehículo en uno de los siguientes estados:

| Estado | Significado | Criterio de Activación (Palabras clave) |
| :--- | :--- | :--- |
| **`SIN MULTAS`** | El vehículo está al día en ese municipio. | *"no presenta"*, *"sin comparendos"*, *"no posee"* |
| **`CON MULTAS`** | El vehículo registra comparendos, multas o acuerdos. | *"comparendo"*, *"multa"*, *"acuerdo de pago"*, *"pendiente"* |
| **`REVISAR`** | No se pudo determinar con certeza (cambio de diseño web). | Ninguna de las anteriores. |
| **`ERROR`** | El portal falló, cayó en timeout o no cargó la página. | Excepciones del sistema, caída del servidor, etc. |

---

## 🛡️ Licencia e Información de Entrega

Este proyecto fue desarrollado como parte del **Trabajo Final - SAVIA**.
Desarrollado con propósitos académicos y de automatización de procesos de movilidad.
