import os
import sys
import json
import csv
from bs4 import BeautifulSoup

def procesar_archivo_trello(archivo_origen):
    archivo_destino = "tabla_tareas_big_bag.csv"
    print(f"============================================================")
    print(f"🔄 Leyendo archivo: {archivo_origen}...")
    
    # 1. Leer el archivo original
    with open(archivo_origen, 'r', encoding='utf-8') as f:
        contenido = f.read().strip()
        
    tareas_encontradas = []

    # 2. Detectar si es un JSON real de Trello o el esqueleto HTML
    if contenido.startswith("<!doctype html") or contenido.startswith("<html"):
        print("⚠️ Alerta: El archivo es un documento HTML, no una base de datos JSON.")
        print("🕵️ Buscando textos legibles en la interfaz guardada...")
        
        soup = BeautifulSoup(contenido, 'html.parser')
        # Intentamos extraer textos de etiquetas comunes por si quedó algo en caché
        for tag in soup.find_all(['div', 'span', 'p']):
            texto = tag.get_text(strip=True)
            if texto and 10 < len(texto) < 150 and not any(x in texto for x in ['{', '}', 'function', 'script', 'cookie']):
                tareas_encontradas.append(texto)
    else:
        # Es un JSON estructurado real (Exportar -> Exportar como JSON en Trello)
        print("🎯 Formato JSON nativo detectado. Extrayendo tarjetas de Trello...")
        try:
            datos_json = json.loads(contenido)
            # Trello guarda las tareas en una lista llamada 'cards'
            if 'cards' in datos_json:
                for card in datos_json['cards']:
                    # Extraemos el nombre de la tarjeta y que no esté archivada (closed=False)
                    if 'name' in card and not card.get('closed', False):
                        tareas_encontradas.append(card['name'])
            else:
                print("❌ El JSON no tiene la estructura nativa de tableros de Trello ('cards' no encontrado).")
        except json.JSONDecodeError as e:
            print(f"❌ Error al parsear el JSON: {e}")
            return

    # 3. Eliminar duplicados manteniendo el orden
    tareas_unicas = list(dict.fromkeys(tareas_encontradas))
    
    if not tareas_unicas:
        print("\n❌ No se pudieron extraer tareas válidas.")
        print("💡 Sugerencia: En Trello web, ve a 'Más' -> 'Imprimir y exportar' -> 'Exportar como JSON' y descarga ese archivo.")
        return

    print(f"📊 Se encontraron {len(tareas_unicas)} tareas únicas.")

    # 4. Guardar los resultados en formato CSV para Excel (con punto y coma ';')
    with open(archivo_destino, mode='w', newline='', encoding='utf-8-sig') as f_csv:
        escritor = csv.writer(f_csv, delimiter=';')
        # Estructura limpia para validar honorarios
        escritor.writerow(['ID', 'Tarea / Detalle de la Actividad', 'Validado (SI/NO)', 'Horas Estimadas'])
        
        for indice, tarea in enumerate(tareas_unicas, start=1):
            escritor.writerow([indice, tarea, '', ''])
            
    print(f"✅ ¡Tabla generada exitosamente!")
    print(f"📁 Archivo guardado en: {os.path.abspath(archivo_destino)}")
    print(f"============================================================")

if __name__ == "__main__":
    # Controlamos si pasaste un archivo por parámetro en la consola
    if len(sys.argv) < 2:
        print("❌ Error de uso. Debes pasar el nombre del archivo como argumento.")
        print("Ejemplo: python procesar_trello.py tu_archivo.json")
    else:
        archivo_input = sys.argv[1]
        if os.path.exists(archivo_input):
            procesar_archivo_trello(archivo_input)
        else:
            print(f"❌ El archivo '{archivo_input}' no existe en este directorio.")