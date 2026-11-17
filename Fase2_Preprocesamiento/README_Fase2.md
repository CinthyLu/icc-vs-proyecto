# Fase 2 — Unidad 2 (Visión por Computador)

Este cuaderno se agrega a la raíz del proyecto `CinthyLu/icc-vs-proyecto`, dentro de `Fase2_Preprocesamiento/`.

## Pasos en VS Code (Windows, terminal PowerShell)

1. Abre **la carpeta raíz del proyecto** (debes ver `data/estructurada/etiquetas.csv`).
2. Crea un entorno virtual: `py -3.11 -m venv .venv` (o `py -m venv .venv` si ya tienes Python compatible).
3. Activa: `.\.venv\Scripts\Activate.ps1`. Si PowerShell bloquea la activación, ejecuta la instalación usando `.\.venv\Scripts\python.exe -m pip ...` directamente.
4. Instala: `python -m pip install -r Fase2_Preprocesamiento/requirements.txt`.
5. En VS Code, abre `Fase2_Preprocesamiento/fase2_preprocesamiento.ipynb`, selecciona el intérprete de `.venv`, ejecuta de arriba abajo.
6. Revisa `Fase2_Preprocesamiento/salidas/candidatas_desenfoque.csv` y el mosaico de imágenes. Marca excluidas en `salidas/exclusiones_manuales.csv` (`archivo,motivo`) y vuelve a ejecutar si corresponde.
7. Para el paso manual, ejecuta `labelme data/anotaciones_muestra`, dibuja polígonos del producto y etiqueta **producto**. Guarda el `.json` junto a cada `.jpg`. Vuelve a ejecutar las celdas de **2.5**.
8. Confirma que `salidas/metricas_segmentacion.csv` tiene métricas y que la cobertura de máscaras de validación y prueba es suficiente para las afirmaciones del informe.
9. Genera HTML con `python -m jupyter nbconvert --to html Fase2_Preprocesamiento/fase2_preprocesamiento.ipynb` (se exportan las salidas ya guardadas; primero debes guardar el cuaderno ejecutado en VS Code).
10. En `.gitignore` **elimina la línea** `Fase2_Preprocesamiento/`, porque actualmente impide versionar el cuaderno. Mantén `data/preprocesada/` si deseas evitar subir los cientos de JPG generados.
11. Haz `git add .gitignore Fase2_Preprocesamiento data/anotaciones_muestra` y `git commit -m "Completar fase 2 de visión por computador"` y `git push origin main` (si trabajas en main y tienes permiso).

## Lo que no está resuelto automáticamente

- El dataset publicado tiene 9 clases; la guía exige **al menos 10**. Añade una décima clase real en `data/estructurada/<clase>/` y sus filas en `data/estructurada/etiquetas.csv` (sin inventar imágenes).
- No hay máscaras de referencia ni cajas de productos publicadas. LabelMe es manual: hay que trazarlas y revisarlas; no uses las máscaras predichas como verdad terreno.
- La limpieza del desenfoque requiere revisión visual. El notebook no elimina automáticamente imágenes de bajo foco.
- La técnica de aumento de este cuaderno transforma fotos de clasificación; para detección/segmentación de aprendizaje profundo también hay que transformar las anotaciones geométricas.
- El cuaderno necesita datos reales del repositorio y las anotaciones para obtener métricas reales; no incluye números simulados.

## Si agregas la décima clase

Captura al menos 20 fotos diferentes de la fruta (cuantas más y más variadas, mejor) y guárdalas, por ejemplo, en `data/base/propio/kiwi/`. Luego, desde la raíz del proyecto, ejecuta:

```powershell
python Fase2_Preprocesamiento/registrar_nueva_clase.py kiwi data/base/propio/kiwi --estado sinestado
```

Si conoces el estado, puedes ejecutar el script por separado para dos carpetas con `--estado fresca` y `--estado dañada`. El script copia imágenes reales a `data/estructurada/kiwi/` y actualiza `data/estructurada/etiquetas.csv`; no inventa imágenes y omite originales previamente registrados. El cuaderno necesita suficientes imágenes **distintas** por clase para la división estratificada (al menos 14 grupos diferentes; recomienda 20 o más).
