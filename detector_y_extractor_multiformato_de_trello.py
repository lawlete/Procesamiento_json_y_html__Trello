import os
import sys
import json
import csv
import re
from datetime import datetime
from bs4 import BeautifulSoup

def limpiar_texto(texto):
    """Limpia caracteres extraños y espacios redundantes."""
    if not texto:
        return ""
    # Quitar emojis de bandera o caracteres de control comunes en PDFs
    texto_limpio = re.sub(r'[\ued00-\uefff]', '', texto)
    return " ".join(texto_limpio.split())

def es_linea_basura(linea):
    """Filtra líneas de diseño, URLs, paginados o textos genéricos del PDF de Trello."""
    linea_lower = linea.lower()
    
    # Patrones de exclusión
    patrones = [
        r'trello\.com',
        r'armado de equipo',
        r'compartir',
        r'page \d+',
        r'^\d+/\d+/\d+, \d+:\d+',  # Fechas de impresión (ej: 4/6/26, 14:39)
        r'^\d+/\d+$',               # Paginados (ej: 1/5, 2/5)
        r'this list has the list limits',
        r'power-up enabled',
        r'highlighted if the number',
        r'^\[example task',
        r'^doing$', r'^to do$', r'^backlog$', r'^design$', r'^testing$', r'^done$', r'^code review$'
    ]
    
    import re
    for patron in patrones:
        if re.search(patron, linea_lower):
            return True
            
    # Si es solo un número de conteo de lista suelto (ej: "1", "24", "4 / 3")
    if re.match(r'^\d+\s*/?\s*\d*$', linea.strip()):
        return True
        
    return False

def procesar_pdf(archivo_origen):
    """Extrae tareas de un archivo impreso a PDF desde Trello."""
    try:
        import pypdf
    except ImportError:
        print("❌ Error: Para procesar PDFs necesitas la librería 'pypdf'.")
        print("💡 Instálala en tu terminal ejecutando: pip install pypdf")
        return []

    print("📖 Extrayendo texto desde PDF...")
    reader = pypdf.PdfReader(archivo_origen)
    lineas_crudas = []
    
    for idx, page in enumerate(reader.pages):
        text = page.extract_text()
        if text:
            # Separamos por saltos de línea para analizar la estructura
            lineas_crudas.extend(text.split('\n'))
            
    registros = []
    fecha_hoy = datetime.now().strftime("%d/%m/%Y")
    
    # Procesar línea por línea buscando tareas reales
    import re
    for linea in lineas_crudas:
        linea_limpia = limpiar_texto(linea)
        
        # Saltamos líneas que sean metadatos de la página de Trello
        if not linea_limpia or len(linea_limpia) < 10 or es_linea_basura(linea_limpia):
            continue
            
        # Detectar posible estado/columna basada en palabras clave
        lista_estado = "Done" if "6000" in linea_limpia or "7000" in linea_limpia else "Tareas"
        if "testing" in linea_limpia.lower() or "prueba" in linea_limpia.lower():
            lista_estado = "Testing"
        elif "diseño" in linea_limpia.lower() or "gabinete" in linea_limpia.lower():
            lista_estado = "Design"
            
        # Si tiene formato de fecha (ej: "3 dic 2025" o "23 ene 2020") intentamos usarla, si no la de hoy
        fecha_actividad = fecha_hoy
        match_fecha = re.search(r'\d{1,2}\s+[a-z]{3}\s+\d{4}', linea_limpia.lower())
        if match_fecha:
            # Quitamos la fecha del nombre de la tarea
            linea_limpia = linea_limpia.replace(match_fecha.group(0), "").strip()
            fecha_actividad = match_fecha.group(0)

        registros.append([linea_limpia, "", lista_estado, fecha_actividad, "", "", ""])
        
    return registros

def procesar_archivo(archivo_origen):
    archivo_salida = 'reporte_trello_alfredo.csv'
    print(f"============================================================")
    print(f"🔄 Analizando archivo de entrada: {archivo_origen}...")
    
    if not os.path.exists(archivo_origen):
        print(f"❌ El archivo '{archivo_origen}' no existe en este directorio.")
        return

    registros_tabla = []

    # 1. DETECCIÓN DE FORMATO SEGÚN EXTENSIÓN O CONTENIDO
    if archivo_origen.lower().endswith('.pdf'):
        print("🎯 Formato PDF detectado.")
        registros_tabla = procesar_pdf(archivo_origen)
        
    else:
        with open(archivo_origen, 'r', encoding='utf-8') as f:
            contenido = f.read().strip()
            
        if contenido.startswith("<!doctype html") or contenido.startswith("<html"):
            print("⚠️ Formato HTML detectado (Página guardada).")
            print("🕵️ Extrayendo tareas de la interfaz web...")
            
            soup = BeautifulSoup(contenido, 'html.parser')
            fecha_hoy = datetime.now().strftime("%d/%m/%Y")
            
            for tag in soup.find_all(['div', 'span', 'p']):
                texto = tag.get_text(strip=True)
                if texto and 12 < len(texto) < 150 and not any(x in texto for x in ['{', '}', 'function', 'script', 'window.', 'styles']):
                    registros_tabla.append([texto, 'Extraído de vista HTML', 'Vista Web', fecha_hoy, '', '', ''])
        else:
            print("🎯 Formato JSON nativo de Trello detectado.")
            try:
                data = json.loads(contenido)
                listas = {lista['id']: lista['name'] for lista in data.get('lists', [])}
                
                for card in data.get('cards', []):
                    if not card.get('closed', False):
                        nombre = card.get('name', 'Sin Tarea')
                        desc = card.get('desc', '').replace('\n', ' ')
                        estado = listas.get(card['idList'], 'Desconocido')
                        
                        fecha_iso = card.get('dateLastActivity', '')
                        if fecha_iso:
                            try:
                                fecha_obj = datetime.strptime(fecha_iso, "%Y-%m-%dT%H:%M:%S.%fZ")
                                fecha_legible = fecha_obj.strftime("%d/%m/%Y")
                            except ValueError:
                                fecha_legible = datetime.now().strftime("%d/%m/%Y")
                        else:
                            fecha_legible = datetime.now().strftime("%d/%m/%Y")
                            
                        registros_tabla.append([nombre, desc, estado, fecha_legible, '', '', ''])
                        
            except json.JSONDecodeError as e:
                print(f"❌ Error al decodificar el JSON: {e}")
                return

    # 2. ELIMINAR DUPLICADOS
    registros_unicos = []
    vistos = set()
    for reg in registros_tabla:
        # Normalizamos para evitar duplicados por un espacio de más
        clave = reg[0].strip().lower()
        if clave not in vistos:
            vistos.add(clave)
            registros_unicos.append(reg)

    if not registros_unicos:
        print("❌ No se pudieron extraer tareas válidas de este archivo.")
        return

    # 3. GUARDAR RESULTADOS EN CSV
    with open(archivo_salida, 'w', newline='', encoding='utf-8-sig') as f_salida:
        escritor = csv.writer(f_salida, delimiter=';')
        escritor.writerow(['Tarea', 'Descripcion', 'Lista/Estado', 'Fecha Ult. Actividad', 'Horas Estimadas', 'Valor U$D', 'Subtotal'])
        escritor.writerows(registros_unicos)
        
    print(f"📊 Se procesaron con éxito {len(registros_unicos)} líneas.")
    print(f"✅ Reporte unificado creado en: {os.path.abspath(archivo_salida)}")
    print(f"============================================================")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ Error: Debes pasar el nombre del archivo (JSON, HTML o PDF) como argumento.")
        print("Uso: python extrae_card_de_json.py ruta_al_archivo")
    else:
        procesar_archivo(sys.argv[1])
