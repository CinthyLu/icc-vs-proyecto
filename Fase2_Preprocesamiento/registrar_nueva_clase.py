"""Incorpora fotografías REALES de una nueva fruta a etiquetas.csv sin perder registros existentes.

Ejemplo desde la raíz del repositorio:
  python Fase2_Preprocesamiento/registrar_nueva_clase.py kiwi data/base/propio/kiwi --estado fresca

Captura primero las fotos. No crea datos artificiales ni anotaciones.
"""
from pathlib import Path
import argparse
import re
import cv2
import numpy as np
import pandas as pd

p = argparse.ArgumentParser(description='Registrar fotos reales de una clase en data/estructurada.')
p.add_argument('clase', help='Nombre sin espacios de la fruta (ej. kiwi)')
p.add_argument('fotos', help='Carpeta con fotos JPG/PNG/JPEG reales')
p.add_argument('--estado', choices=['fresca', 'dañada', 'sinestado'], default='sinestado')
args = p.parse_args()

clase = args.clase.lower().strip()
if not re.fullmatch('[a-záéíóúüñ0-9_-]+', clase):
    p.error('La clase debe ser una palabra sin espacios, por ejemplo kiwi o piña.')
raiz = Path(__file__).resolve().parent.parent
origen = Path(args.fotos).expanduser()
if not origen.is_absolute():
    origen = raiz / origen
origen = origen.resolve()
if not origen.is_dir():
    p.error(f'La carpeta no existe: {origen}')
dataset = raiz / 'data' / 'estructurada'
csv = dataset / 'etiquetas.csv'
if not csv.exists():
    p.error(f'Falta {csv}')
metadatos = pd.read_csv(csv).fillna('')
archivos_existentes = set(metadatos.archivo.astype(str))
originales_existentes = set(metadatos.original.astype(str))
fotos = sorted(x for x in origen.iterdir() if x.is_file() and x.suffix.lower() in {'.jpg', '.jpeg', '.png'})
if not fotos:
    p.error('No se encontraron fotos JPG, JPEG o PNG en la carpeta.')
destino = dataset / clase
destino.mkdir(exist_ok=True)
estado_archivo = args.estado
estado_csv = '-' if args.estado == 'sinestado' else args.estado
nuevas = []
numero = 1
for foto in fotos:
    # ID independiente de la ruta absoluta de Windows. El sufijo diferencia dos fotos con el mismo nombre.
    clave = f'propio/{clase}/{estado_archivo}/{foto.name}'
    if clave in originales_existentes:
        continue
    try:
        bgr = cv2.imdecode(np.fromfile(str(foto), dtype=np.uint8), cv2.IMREAD_COLOR)
    except (cv2.error, OSError, ValueError):
        bgr = None
    if bgr is None:
        print('Omitida imagen ilegible:', foto.name)
        continue
    while True:
        nombre = f'{clase}_{estado_archivo}_original_{numero:04d}.jpg'
        rel = f'{clase}/{nombre}'
        numero += 1
        if rel not in archivos_existentes and not (destino / nombre).exists():
            break
    ok, buffer = cv2.imencode('.jpg', bgr)
    if not ok:
        print('No se pudo codificar:', foto.name)
        continue
    buffer.tofile(str(destino / nombre))
    nuevas.append({'archivo': rel, 'clase': clase, 'estado': estado_csv,
                   'fuente': 'original', 'original': clave})
    archivos_existentes.add(rel)
    originales_existentes.add(clave)
if nuevas:
    metadatos = pd.concat([metadatos, pd.DataFrame(nuevas)], ignore_index=True)
    metadatos.to_csv(csv, index=False, encoding='utf-8-sig')
print('Fotos agregadas:', len(nuevas))
print('Clases registradas:', metadatos.clase.nunique())
if metadatos.clase.nunique() < 10:
    print('Aún faltan clases para llegar a las 10 exigidas por la guía.')
print('Revisa etiquetas.csv y vuelve a ejecutar el notebook Fase 2.')
