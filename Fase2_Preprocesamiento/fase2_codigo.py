# Exportación legible del código del notebook Fase 2.
# Para ejecutar y visualizar, se recomienda el cuaderno .ipynb en VS Code.


# ===== Celda de código 2 =====
from pathlib import Path
import hashlib
import json
import shutil
import cv2
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split

candidatas = [Path.cwd().resolve(), *Path.cwd().resolve().parents]
RAIZ = next((p for p in candidatas if (p / 'data/estructurada/etiquetas.csv').is_file()), None)
if RAIZ is None:
    raise FileNotFoundError('Abre la carpeta raíz icc-vs-proyecto en VS Code antes de ejecutar.')
DATA = RAIZ / 'data/estructurada'
TRABAJO = RAIZ / 'Fase2_Preprocesamiento'
SALIDAS = TRABAJO / 'salidas'
FIGURAS = TRABAJO / 'figuras'
AUG = RAIZ / 'data/preprocesada/train_aug'
ANOTACIONES = RAIZ / 'data/anotaciones_muestra'
for d in [SALIDAS, FIGURAS, AUG, ANOTACIONES]:
    d.mkdir(parents=True, exist_ok=True)
RNG = np.random.default_rng(42)

def leer_imagen(ruta):
    # np.fromfile evita problemas de OpenCV con nombres como *_dañada_*.jpg en Windows.
    ruta = Path(ruta)
    if not ruta.is_file(): return None
    try:
        return cv2.imdecode(np.fromfile(str(ruta), dtype=np.uint8), cv2.IMREAD_COLOR)
    except (cv2.error, OSError, ValueError):
        return None

def guardar_imagen(ruta, imagen):
    ruta = Path(ruta)
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ok, bytes_jpg = cv2.imencode('.jpg', imagen)
    if not ok: raise IOError(f'No se pudo codificar {ruta}')
    bytes_jpg.tofile(str(ruta))

metadatos = pd.read_csv(DATA / 'etiquetas.csv')
columnas = {'archivo', 'clase', 'estado', 'fuente', 'original'}
assert columnas.issubset(metadatos.columns), f'Faltan columnas: {columnas - set(metadatos.columns)}'
print('Raíz:', RAIZ)
print('Filas en etiquetas.csv:', len(metadatos))
print('Clases:', sorted(metadatos.clase.dropna().unique()))
if metadatos.clase.nunique() < 10:
    print('ATENCIÓN: la guía exige al menos 10 clases. Debes añadir otra clase con imágenes y filas en etiquetas.csv.')

# ===== Celda de código 4 =====
UMBRAL_FOCO = 50.0   # Heurística de revisión, no criterio absoluto; cambia con tamaño y textura.
registros = []
for fila in metadatos.to_dict('records'):
    relativo = str(fila['archivo']).replace('\\', '/')
    ruta = DATA / relativo
    info = dict(fila)
    info.update(ruta=str(ruta), valido=False, problema='', foco=np.nan, sha256='', ancho=np.nan, alto=np.nan)
    if Path(relativo).parts[0] != str(fila['clase']):
        info['problema'] = 'clase_carpeta_distinta'
    elif not ruta.is_file():
        info['problema'] = 'archivo_ausente'
    else:
        im = leer_imagen(ruta)
        if im is None or im.ndim != 3:
            info['problema'] = 'imagen_ilegible'
        else:
            alto, ancho = im.shape[:2]
            gris = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)
            factor = min(1.0, 512 / max(ancho, alto))
            mini = cv2.resize(gris, (max(1, round(ancho*factor)), max(1, round(alto*factor))))
            info.update(valido=True, ancho=ancho, alto=alto,
                        foco=float(cv2.Laplacian(mini, cv2.CV_64F).var()),
                        sha256=hashlib.sha256(ruta.read_bytes()).hexdigest())
    registros.append(info)

auditoria = pd.DataFrame(registros)
auditoria.to_csv(SALIDAS / 'auditoria_calidad.csv', index=False, encoding='utf-8-sig')
print('Archivos legibles y con clase coincidente:', int(auditoria.valido.sum()), '/', len(auditoria))
print('Errores:', auditoria.loc[~auditoria.valido, 'problema'].value_counts().to_dict())
revisar = auditoria.loc[auditoria.valido & (auditoria.foco < UMBRAL_FOCO)].copy()
revisar[['archivo', 'clase', 'estado', 'foco']].to_csv(SALIDAS / 'candidatas_desenfoque.csv', index=False)
print('Posibles fotos borrosas (REVISAR, no eliminar automáticamente):', len(revisar))

# Archivo editable: añade manualmente filas del tipo "clase/foto.jpg,muy_borrosa".
archivo_excluir = SALIDAS / 'exclusiones_manuales.csv'
if not archivo_excluir.exists():
    pd.DataFrame(columns=['archivo', 'motivo']).to_csv(archivo_excluir, index=False)
excluidas = set(pd.read_csv(archivo_excluir)['archivo'].dropna().astype(str))
limpio = auditoria.loc[auditoria.valido & ~auditoria.archivo.isin(excluidas)].copy()
antes = len(limpio)
limpio = limpio.drop_duplicates(subset='sha256', keep='first').copy()
print('Excluidas manualmente:', len(excluidas), '| duplicados binarios excluidos:', antes-len(limpio))
print('Imágenes útiles tras la limpieza:', len(limpio))
print('Distribución por clase:')
print(limpio.clase.value_counts().sort_index().to_string())
limpio.to_csv(SALIDAS / 'dataset_limpio.csv', index=False, encoding='utf-8-sig')

# ===== Celda de código 5 =====
# Inspección visual de las imágenes más desenfocadas para justificar exclusiones.
peores = revisar.sort_values('foco').head(12)
if not peores.empty:
    fig, ejes = plt.subplots(3, 4, figsize=(13, 10))
    for ax in ejes.flat: ax.axis('off')
    for ax, (_, fila) in zip(ejes.flat, peores.iterrows()):
        bgr = leer_imagen(DATA / fila['archivo'])
        ax.imshow(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB))
        ax.set_title(f"{Path(fila['archivo']).name[:25]}\nfoco={fila['foco']:.1f}", fontsize=8)
        ax.axis('off')
    plt.tight_layout()
    fig.savefig(FIGURAS / '01_revision_desenfoque.png', dpi=150)
    plt.show()
print('Para descartar imágenes, edita exclusiones_manuales.csv y vuelve a ejecutar desde 2.1.')

# ===== Celda de código 7 =====
def procesar(bgr):
    hsv = cv2.cvtColor(bgr, cv2.COLOR_BGR2HSV)
    h, s, v = cv2.split(hsv)
    def volver(nuevo_v):
        return cv2.cvtColor(cv2.merge((h, s, nuevo_v)), cv2.COLOR_HSV2BGR)
    clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
    return {
        'Original': bgr,
        'Normalización V': volver(cv2.normalize(v, None, 0, 255, cv2.NORM_MINMAX)),
        'Ecualización global V': volver(cv2.equalizeHist(v)),
        'CLAHE V': volver(clahe.apply(v)),
        'Filtro media 5x5': cv2.blur(bgr, (5, 5)),
        'Filtro mediana 5': cv2.medianBlur(bgr, 5),
        'Filtro Gaussiano 5x5': cv2.GaussianBlur(bgr, (5, 5), 0)
    }

ejemplos = pd.concat([grupo.head(1) for _, grupo in limpio.groupby('clase')]).head(3)
for n, fila in enumerate(ejemplos.itertuples(), start=1):
    im = leer_imagen(DATA / fila.archivo)
    variantes = procesar(im)
    fig, ejes = plt.subplots(2, 4, figsize=(15, 8))
    for ax in ejes.flat: ax.axis('off')
    for ax, (nombre, bgr) in zip(ejes.flat, variantes.items()):
        ax.imshow(cv2.cvtColor(bgr, cv2.COLOR_BGR2RGB)); ax.set_title(nombre, fontsize=10); ax.axis('off')
    fig.suptitle(f'{fila.archivo}', fontsize=11)
    plt.tight_layout(); fig.savefig(FIGURAS / f'02_preprocesamiento_{n}.png', dpi=150); plt.show()

# ===== Celda de código 8 =====
# Comparación de filtros sobre imágenes alteradas artificialmente; PSNR respecto a la original.
if len(limpio):
    ejemplo = cv2.resize(leer_imagen(DATA / limpio.iloc[0]['archivo']), (256, 256))
    ruido = RNG.normal(0, 20, ejemplo.shape)
    gauss_perturbada = np.clip(ejemplo.astype(np.float32) + ruido, 0, 255).astype(np.uint8)
    sal_pimienta = ejemplo.copy()
    mapa = RNG.random(ejemplo.shape[:2])
    sal_pimienta[mapa < .025] = 0; sal_pimienta[mapa > .975] = 255
    tabla_psnr = []
    for tipo, contaminada in [('gaussiano', gauss_perturbada), ('sal_pimienta', sal_pimienta)]:
        resultados = {'ruidosa': contaminada,
                      'media': cv2.blur(contaminada, (5,5)),
                      'mediana': cv2.medianBlur(contaminada, 5),
                      'gaussiano': cv2.GaussianBlur(contaminada, (5,5), 0)}
        for filtro, salida in resultados.items():
            tabla_psnr.append({'ruido': tipo, 'filtro': filtro, 'PSNR_dB': cv2.PSNR(ejemplo, salida)})
    psnr = pd.DataFrame(tabla_psnr)
    psnr.to_csv(SALIDAS / 'comparacion_filtros_psnr.csv', index=False)
    print(psnr.pivot(index='filtro', columns='ruido', values='PSNR_dB').round(2))

# ===== Celda de código 10 =====
if len(limpio) == 0:
    raise ValueError('No hay imágenes válidas. Revisa las rutas del dataset.')
limpio['grupo_origen'] = limpio.apply(
    lambda f: str(f['original']).strip() if pd.notna(f['original']) and str(f['original']).strip() not in ['', '-']
    else str(f['sha256']), axis=1
)
# Si un origen aparece con varias clases, se detiene para evitar una partición errónea.
grupos = limpio.groupby('grupo_origen')['clase'].agg(['first', 'nunique']).reset_index()
grupos.columns = ['grupo_origen', 'clase', 'n_clases']
assert (grupos.n_clases == 1).all(), 'Hay un mismo archivo original asignado a clases diferentes; revisa etiquetas.csv.'
por_clase = grupos.clase.value_counts()
assert por_clase.min() >= 14, f'Se necesitan suficientes grupos por clase para estratificar: {por_clase.to_dict()}'
entrenamiento, temporal = train_test_split(grupos, test_size=0.30, random_state=42, stratify=grupos.clase)
validacion, prueba = train_test_split(temporal, test_size=0.50, random_state=42, stratify=temporal.clase)
partes = pd.concat([entrenamiento.assign(particion='train'),
                   validacion.assign(particion='val'),
                   prueba.assign(particion='test')], ignore_index=True)
division = limpio.merge(partes[['grupo_origen', 'particion']], on='grupo_origen', validate='many_to_one')
assert division.archivo.nunique() == len(division)
assert (division.groupby('grupo_origen').particion.nunique() == 1).all()
division.to_csv(SALIDAS / 'division_dataset.csv', index=False, encoding='utf-8-sig')
print('División real sobre imágenes:')
print(pd.DataFrame({'total': division.particion.value_counts(),
                    '%': (division.particion.value_counts(normalize=True) * 100).round(2)}))
print('\nDistribución por clase y partición:')
print(pd.crosstab(division.clase, division.particion))

# ===== Celda de código 12 =====
def aumentos(bgr):
    alto, ancho = bgr.shape[:2]
    cambio_luz = cv2.convertScaleAbs(bgr, alpha=1.12, beta=10)
    matriz = cv2.getRotationMatrix2D((ancho/2, alto/2), 10, 1.06)
    rotada_escalada = cv2.warpAffine(bgr, matriz, (ancho, alto),
                                    flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    ocluida = bgr.copy()
    cv2.rectangle(ocluida, (int(.42*ancho), int(.42*alto)),
                  (int(.55*ancho), int(.57*alto)), (90, 90, 90), -1)
    desenfoque = cv2.GaussianBlur(bgr, (3, 3), 0.7)
    return {'iluminacion': cambio_luz, 'rotacion_escala': rotada_escalada,
            'oclusion': ocluida, 'desenfoque': desenfoque}

MAX_ORIGINALES_POR_CLASE = 12
seleccion = pd.concat([
    grupo.sample(n=min(len(grupo), MAX_ORIGINALES_POR_CLASE), random_state=42)
    for _, grupo in division.loc[division.particion == 'train'].groupby('clase')
], ignore_index=True)
reg_aumentos = []
for fila in seleccion.itertuples():
    original = leer_imagen(DATA / fila.archivo)
    if original is None: continue
    for nombre, imagen in aumentos(original).items():
        destino = AUG / fila.clase / f'{Path(fila.archivo).stem}__{nombre}.jpg'
        destino.parent.mkdir(parents=True, exist_ok=True)
        guardar_imagen(destino, imagen)
        reg_aumentos.append({'archivo_original': fila.archivo, 'clase': fila.clase,
                             'aumento': nombre, 'destino': str(destino.relative_to(RAIZ)),
                             'particion': 'train'})
aumentados = pd.DataFrame(reg_aumentos)
aumentados.to_csv(SALIDAS / 'registro_augmentation.csv', index=False)
print('Ejemplos aumentados creados:', len(aumentados))
assert set(aumentados.particion) == {'train'}, 'No se deben aumentar validación ni prueba.'
if len(seleccion):
    original = leer_imagen(DATA / seleccion.iloc[0]['archivo'])
    dic = {'original': original, **aumentos(original)}
    fig, ejes = plt.subplots(1, 5, figsize=(15, 4))
    for ax, (nombre, imagen) in zip(ejes, dic.items()):
        ax.imshow(cv2.cvtColor(imagen, cv2.COLOR_BGR2RGB)); ax.set_title(nombre); ax.axis('off')
    plt.tight_layout(); fig.savefig(FIGURAS / '03_augmentation.png', dpi=150); plt.show()

# ===== Celda de código 14 =====
N_POR_CLASE_Y_PARTICION = 2
muestras = []
for (clase, particion), grupo in division.loc[division.particion.isin(['val','test'])].groupby(['clase','particion']):
    elegidas = grupo.sample(n=min(N_POR_CLASE_Y_PARTICION, len(grupo)), random_state=42)
    for fila in elegidas.itertuples():
        nombre = Path(fila.archivo).name
        destino = ANOTACIONES / nombre
        if not destino.exists():
            shutil.copy2(DATA / fila.archivo, destino)
        muestras.append({'clase': clase, 'particion': particion, 'archivo': fila.archivo,
                         'imagen_anotacion': destino.name, 'json': destino.with_suffix('.json').name})
muestras = pd.DataFrame(muestras).sort_values(['particion','clase','archivo']).reset_index(drop=True)
muestras.to_csv(SALIDAS / 'muestras_para_anotar.csv', index=False)
print('Total imágenes elegidas para máscaras manuales:', len(muestras))
print('Aún sin anotar:', sum(not (ANOTACIONES / nombre).is_file() for nombre in muestras['json']))
print('Abre LabelMe desde la terminal: labelme data/anotaciones_muestra')

# ===== Celda de código 16 =====
TAM = 256

def segmentar(bgr, metodo='saturacion'):
    img = cv2.resize(bgr, (TAM, TAM), interpolation=cv2.INTER_AREA)
    gris = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    if metodo == 'saturacion':
        canal = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)[:, :, 1]
        bandera = cv2.THRESH_BINARY + cv2.THRESH_OTSU
    elif metodo == 'gris_invertida':
        canal = gris
        bandera = cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU
    else:
        raise ValueError(f'Método desconocido: {metodo}')
    _, umbral = cv2.threshold(canal, 0, 255, bandera)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5,5))
    morfo = cv2.morphologyEx(umbral, cv2.MORPH_OPEN, kernel)
    morfo = cv2.morphologyEx(morfo, cv2.MORPH_CLOSE, kernel)
    canny = cv2.Canny(gris, 60, 150)
    contornos, _ = cv2.findContours(morfo, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    # Rechazamos componentes demasiado pequeños o que ocupan prácticamente todo el encuadre.
    aceptados = [c for c in contornos if .01*TAM*TAM <= cv2.contourArea(c) <= .90*TAM*TAM]
    mascara = np.zeros((TAM,TAM), dtype=np.uint8)
    caja = None
    recorte = None
    if aceptados:
        contorno = max(aceptados, key=cv2.contourArea)
        cv2.drawContours(mascara, [contorno], -1, 255, -1)
        x,y,w,h = cv2.boundingRect(contorno)
        caja = (x,y,w,h)
        recorte = img[y:y+h, x:x+w]
    resultado = img.copy()
    if caja is not None:
        x,y,w,h = caja
        cv2.rectangle(resultado, (x,y), (x+w,y+h), (0,255,0), 2)
    return dict(imagen=img, umbral=umbral, morfologia=morfo, canny=canny,
                mascara=mascara, caja=caja, recorte=recorte, resultado=resultado)

def mascara_labelme(ruta_json, alto, ancho):
    """Convierte polígonos reales con etiqueta 'producto' a máscara binaria, sin generar pseudoetiquetas."""
    with open(ruta_json, 'r', encoding='utf-8') as f:
        anot = json.load(f)
    original = np.zeros((alto, ancho), np.uint8)
    polys = 0
    for shape in anot.get('shapes', []):
        if str(shape.get('label', '')).strip().lower() != 'producto':
            continue
        if shape.get('shape_type', 'polygon') != 'polygon' or len(shape.get('points', [])) < 3:
            continue
        puntos = np.rint(np.array(shape['points'], dtype=float)).astype(np.int32)
        cv2.fillPoly(original, [puntos], 255)
        polys += 1
    if polys == 0:
        raise ValueError(f'No existe un polígono etiquetado producto en {ruta_json.name}')
    return cv2.resize(original, (TAM,TAM), interpolation=cv2.INTER_NEAREST)

def metricas(pred, verdad):
    a = pred > 0; b = verdad > 0
    inter = np.logical_and(a,b).sum()
    union = np.logical_or(a,b).sum()
    iou = inter / union if union else 1.0
    dice = (2 * inter) / (a.sum() + b.sum()) if (a.sum() + b.sum()) else 1.0
    return float(iou), float(dice)

anotadas = []
for fila in muestras.itertuples():
    ruta_img = ANOTACIONES / fila.imagen_anotacion
    ruta_json = ANOTACIONES / fila.json
    if not ruta_json.exists():
        continue
    im = leer_imagen(ruta_img)
    if im is None:
        print('No se pudo leer imagen anotada:', ruta_img.name)
        continue
    try:
        mascara_gt = mascara_labelme(ruta_json, *im.shape[:2])
    except (ValueError, KeyError, json.JSONDecodeError) as err:
        print('Revisar anotación:', err)
        continue
    for metodo in ['saturacion', 'gris_invertida']:
        pred = segmentar(im, metodo)['mascara']
        iou, dice = metricas(pred, mascara_gt)
        anotadas.append({'archivo':fila.archivo, 'clase':fila.clase, 'particion':fila.particion,
                          'metodo':metodo, 'IoU':iou, 'Dice':dice})
evaluacion = pd.DataFrame(anotadas, columns=['archivo','clase','particion','metodo','IoU','Dice'])

total = muestras.groupby('particion').size()
cubiertas = evaluacion.loc[evaluacion.metodo == 'saturacion'].groupby('particion').archivo.nunique()
print('Cobertura real de máscaras:', {p:f'{cubiertas.get(p,0)}/{total[p]}' for p in total.index})

if evaluacion.empty:
    mejor_metodo = 'saturacion'
    print('PENDIENTE: anotar imágenes con LabelMe. No hay métricas de segmentación todavía.')
else:
    val = evaluacion.loc[evaluacion.particion == 'val']
    if not val.empty:
        medias_val = val.groupby('metodo')['IoU'].mean()
        mejor_metodo = str(medias_val.idxmax())
        print('IoU en validación para elegir el método:', medias_val.round(3).to_dict())
    else:
        mejor_metodo = 'saturacion'
        print('Sin máscaras de validación: método por defecto, sin selección fundamentada.')
    print('Método seleccionado:', mejor_metodo)
    final = evaluacion.loc[(evaluacion.particion == 'test') & (evaluacion.metodo == mejor_metodo)]
    if len(final):
        print('Resultados en las muestras anotadas de prueba (NO en todo el dataset):')
        print(final.groupby('clase')[['IoU','Dice']].agg(['count','mean']).round(3))
        print('Promedio de prueba:', final[['IoU','Dice']].mean().round(3).to_dict())
    else:
        print('PENDIENTE: anotar imágenes de prueba para calcular IoU y Dice.')
    evaluacion.to_csv(SALIDAS / 'metricas_segmentacion.csv', index=False)

# ===== Celda de código 17 =====
# Visualizar entradas, pasos intermedios, bordes, contornos y recorte.
ejemplos_seg = muestras.loc[muestras.particion == 'test'].head(4)
for n, fila in enumerate(ejemplos_seg.itertuples(), 1):
    im = leer_imagen(ANOTACIONES / fila.imagen_anotacion)
    if im is None: continue
    seg = segmentar(im, mejor_metodo)
    elementos = [('Original', seg['imagen']), ('Umbral Otsu', seg['umbral']),
                 ('Morfología', seg['morfologia']), ('Canny', seg['canny']),
                 ('Contorno y caja', seg['resultado']), ('Máscara predicha', seg['mascara'])]
    if seg['recorte'] is not None:
        elementos.append(('Recorte', seg['recorte']))
    fig, ejes = plt.subplots(1, len(elementos), figsize=(3 * len(elementos), 3.5))
    for ax, (titulo, dibujo) in zip(ejes, elementos):
        ax.imshow(cv2.cvtColor(dibujo, cv2.COLOR_BGR2RGB) if dibujo.ndim == 3 else dibujo,
                  cmap=None if dibujo.ndim == 3 else 'gray', vmin=0 if dibujo.ndim==2 else None,
                  vmax=255 if dibujo.ndim==2 else None)
        ax.set_title(titulo, fontsize=9); ax.axis('off')
    plt.tight_layout(); fig.savefig(FIGURAS / f'04_segmentacion_{n}.png', dpi=150); plt.show()
