import json
import csv
from datetime import datetime

# 1. Colocá el nombre exacto de tu archivo JSON aquí
archivo_json = '8h6pZ8qQ - proyecto-big-bag 28-2-26.json' 

def procesar_trello():
    try:
        with open(archivo_json, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Mapeo de IDs de listas a nombres para saber en qué columna están
        listas = {lista['id']: lista['name'] for lista in data['lists']}
        
        # Crear el archivo CSV de salida
        with open('reporte_trello_alfredo.csv', 'w', newline='', encoding='utf-8-sig') as f_salida:
            escritor = csv.writer(f_salida)
            # Encabezados de la tabla
            escritor.writerow(['Tarea', 'Descripcion', 'Lista/Estado', 'Fecha Ult. Actividad', 'Horas Estimadas', 'Valor U$D', 'Subtotal'])
            
            for card in data['cards']:
                # Solo procesamos tarjetas que NO estén en el archivo (eliminadas)
                if not card['closed']:
                    nombre = card['name']
                    desc = card['desc'].replace('\n', ' ') # Limpiamos saltos de línea
                    estado = listas.get(card['idList'], 'Desconocido')
                    
                    # Convertir fecha de última actividad a formato legible
                    fecha_iso = card['dateLastActivity']
                    fecha_obj = datetime.strptime(fecha_iso, "%Y-%m-%dT%H:%M:%S.%fZ")
                    fecha_legible = fecha_obj.strftime("%d/%m/%Y")
                    
                    # Escribimos la fila (dejamos vacíos los campos de dinero para completar luego)
                    escritor.writerow([nombre, desc, estado, fecha_legible, '', '', ''])
        
        print("✅ Proceso completado. Se ha creado el archivo 'reporte_trello_alfredo.csv'")
        
    except FileNotFoundError:
        print(f"❌ Error: No se encontró el archivo '{archivo_json}'. Asegurate de que esté en la misma carpeta que el script.")
    except Exception as e:
        print(f"❌ Ocurrió un error: {e}")

if __name__ == "__main__":
    procesar_trello()