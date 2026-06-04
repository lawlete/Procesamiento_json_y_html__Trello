import os
import sys
import json
import csv
from datetime import datetime
from bs4 import BeautifulSoup

def procesar_archivo(archivo_origen):
    print(f"============================================================")
    print(f"🔄 Analizando archivo de entrada: {archivo_origen}...")
    
    with open(archivo_origen, 'r', encoding='utf-8') as f:
        contenido = f.read().strip()
        
    registros_tabla = []

    # DETECCIÓN DE FORMATO: ¿Es el esqueleto HTML o un JSON de Trello válido?
    if contenido.startswith("<!doctype html") or contenido.startswith("<html"):
        print("⚠️ Formato HTML detectado (Página guardada).")
        print("🕵️ Extrayendo tareas visibles de la interfaz...")
        
        soup = BeautifulSoup(contenido, 'html.parser')
        fecha_hoy = datetime.now().strftime("%d/%m/%Y")
        
        # Al ser HTML no tenemos metadatos complejos; barremos textos para no perder la info
        for tag in soup.find_all(['div', 'span', 'p']):
            texto = tag.get_text(strip=True)
            # Filtro básico para limpiar código residual de la página
            if texto and 12 < len(texto) < 150 and not any(x in texto for x in ['{', '}', 'function', 'script', 'window.', 'styles']):
                # Armamos la estructura de tu tabla original
                registros_tabla.append([texto, 'Extraído de interfaz HTML', 'Vista Web', fecha_hoy, '', '', ''])
    else:
        print("🎯 Formato JSON nativo de Trello detectado.")
        try:
            data = json.loads(contenido)
            
            # Mapeo de IDs de listas a nombres (Tu lógica original)
            listas = {lista['id']: lista['name'] for lista in data.get('lists', [])}
            
            for card in data.get('cards', []):
                if not card.get('closed', False):
                    nombre = card.get('name', 'Sin Tarea')
                    desc = card.get('desc', '').replace('\n', ' ')
                    estado = listas.get(card['idList'], 'Desconocido')
                    
                    # Formatear la fecha original de Trello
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
            print(f"❌ Error crítico al decodificar el JSON: {e}")
            return

    # Quitar duplicados manteniendo el orden de las líneas
    registros_unicos = []
    vistos = set()
    for reg in registros_tabla:
        if reg[0] not in vistos:
            vistos.add(reg[0])
            registros_unicos.append(reg)

    if not registros_unicos:
        print("❌ No se encontraron tareas o registros procesables en el archivo.")
        return

    # GUARDAR REPORTE (Con punto y coma ';' para compatibilidad nativa en Excel)
    archivo_salida = 'reporte_trello_alfredo.csv'
    with open(archivo_salida, 'w', newline='', encoding='utf-8-sig') as f_salida:
        escritor = csv.writer(f_salida, delimiter=';')
        # Encabezados originales tuyos
        escritor.writerow(['Tarea', 'Descripcion', 'Lista/Estado', 'Fecha Ult. Actividad', 'Horas Estimadas', 'Valor U$D', 'Subtotal'])
        escritor.writerows(registros_unicos)
        
    print(f"📊 Se procesaron con éxito {len(registros_unicos)} líneas.")
    print(f"✅ Archivo unificado creado: {os.path.abspath(archivo_salida)}")
    print(f"============================================================")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("❌ Error: Debes pasar el nombre del archivo JSON o HTML como argumento.")
        print("Uso: python extrae_card_de_json.py nombre_del_archivo.json")
    else:
        archivo_target = sys.argv[1]
        if os.path.exists(archivo_target):
            procesar_archivo(archivo_target)
        else:
            print(f"❌ El archivo '{archivo_target}' no existe en esta carpeta.")