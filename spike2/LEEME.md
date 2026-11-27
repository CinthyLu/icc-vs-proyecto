# Spike 2 — Sebastián / A1

1. Extraer el ZIP en la raíz del repositorio para obtener la carpeta `spike2_a1/` (o copiar allí los archivos).
2. Crear `data/base/nucleo_spike2/` y colocar únicamente las 88 fotografías propias aprobadas: 56 mango, 18 manzana, 14 banano. No copiar el dataset público.
3. Instalar `python -m pip install -r spike2_a1/requirements_spike2.txt` en el entorno virtual del repositorio.
4. Ejecutar `python -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 spike2_a1/faseA1_inventario_calidad.ipynb` desde la raíz. También se puede usar Run All en VS Code con el kernel correcto.
5. Abrir `spike2_a1/salidas/`: revisar nombres, métricas, duplicados y las seis peores imágenes en `figuras/`. Completar `revision_visual.csv` con aceptar/descartar y un motivo para cada alerta visual. Reejecutar; si se renombra una foto, regenerar revision_visual.csv guardando antes una copia de las decisiones anteriores. Revisar y cerrar ADR-01.md y ADR-02.md generadas en salidas/.
6. Exportar `python -m jupyter nbconvert --to html spike2_a1/faseA1_inventario_calidad.ipynb`.
7. Entregar el cuaderno, HTML, salidas, figuras y las seis máscaras propias (4 banano, 2 mango; no generadas automáticamente). No subir fotos ni publicar el núcleo sin acordarlo con el grupo.

El archivo fuentes.csv es opcional y solo se usa si el equipo tiene fuentes documentadas; columnas archivo (ruta relativa al repositorio) y fuente. Por defecto todas son `propio`. No se asigna una fuente distinta por persona sin evidencia.

La decisión de calidad debe revisarse en imágenes reales; el código no elimina archivos. MD5 no detecta fotografías similares con bytes distintos. No se requiere Dice para A1; el Frente B lo utiliza en segmentación. El cálculo de brillo y quemados usa V de HSV, sigma es un estimador de ruido del residual de mediana y no un valor real conocido. Si el núcleo difiere de 88 el cuaderno escribe inventario y se detiene. No usar salidas anteriores como resultados de una ejecución nueva fallida.
