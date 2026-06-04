# Extractor Multiformato de Tareas desde Trello

Este proyecto contiene un conjunto de herramientas y scripts de automatización en Python desarrollados para la extracción, limpieza e ingeniería de datos de tableros de Trello. Su objetivo principal es consolidar las actividades del backend y desarrollo de hardware en planillas estructuradas para la auditoría de proyectos y la liquidación de honorarios profesionales.

## 🚀 Características del Extractor Unificado

El script principal tiene la capacidad de detectar el formato de entrada de manera dinámica y procesar tres variantes de origen:
1. **JSON Nativo:** Mapea los identificadores de listas (`lists`) y extrae los nombres y descripciones de las tarjetas activas (`cards`).
2. **HTML Interfaz:** Realiza web scraping automatizado mediante `BeautifulSoup` para rescatar textos estructurados cuando la sesión web genera volcados de precarga.
3. **PDF Impresión:** Utiliza un parser basado en `pypdf` para escanear documentos impresos de tableros, aislando descripciones técnicas y descartando metadatos redundantes de la UI de Atlassian.

## 📂 Estructura del Repositorio y Archivos de Salida

El repositorio está protegido por políticas estrictas de Git, almacenando únicamente los módulos de código ejecutable. A continuación se detalla qué hace cada script y su respectivo archivo de salida:

* 📄 `detector_y_extractor_multiformato_de_trello.py`: Módulo principal avanzado. Soporta formatos combinados y limpieza por expresiones regulares.
  * **Salida:** Genera un reporte consolidado en la raíz llamado `reporte_trello_alfredo.csv`.
* 📄 `extrae_card_de_json.py`: Script unificado y optimizado para la lectura de argumentos por consola. Procesa tanto archivos JSON nativos como volcados HTML y PDFs.
  * **Salida:** Exporta directamente al archivo estandarizado `reporte_trello_alfredo.csv`.
* 📄 `procesar_trello.py`: Script auxiliar para pruebas rápidas de scraping sobre estructuras HTML.
  * **Salida:** Genera una tabla simplificada llamada `tabla_tareas_big_bag.csv`.

*(Nota: Los entornos virtuales `venv`, reportes finales `.csv`, planillas `.xlsx` y archivos de datos origen `.json` o `.pdf` se encuentran excluidos del control de versiones mediante el archivo `.gitignore`).*

## 🛠️ Requisitos e Instalación

Para ejecutar los scripts dentro de tu entorno virtual (`venv`), asegúrate de contar con las siguientes dependencias instaladas:

```bash
pip install beautifulsoup4 pypdf