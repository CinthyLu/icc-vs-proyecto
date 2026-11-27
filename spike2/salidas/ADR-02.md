# ADR-02 — Control de calidad

**Estado:** propuesta basada en métricas; revisar alertas visuales antes de cerrar.

## Contexto
La calidad y la resolución de las capturas pueden variar. Hay que detectar duplicados, imágenes ilegibles y baja nitidez sin perder diversidad innecesariamente.

## Opciones
Sin filtro de nitidez, mediana global/5 y mediana por fuente/5. Los percentiles de brillo, ruido y quemados se usan como alertas de revisión, no como descartes automáticos.

## Evidencia
**Comparación de políticas de nitidez**

| politica               |   marcadas_por_nitidez |
|:-----------------------|-----------------------:|
| sin filtro de nitidez  |                      0 |
| mediana global / 5     |                      3 |
| mediana por fuente / 5 |                      3 |

**Umbrales por fuente**

| fuente   |   n_validas | criterio   |   nitidez_min |   brillo_min |   brillo_max |   ruido_max |   quemados_max |
|:---------|------------:|:-----------|--------------:|-------------:|-------------:|------------:|---------------:|
| propio   |          92 | por fuente |        20.164 |       77.271 |        183.8 |        2.15 |         31.518 |

**Resumen por fuente**

| fuente   |   total |   limpias |   descartadas |   pendientes |   ms_medio |   memoria_media_mib |   descartadas_pct |   pendientes_pct |
|:---------|--------:|----------:|--------------:|-------------:|-----------:|--------------------:|------------------:|-----------------:|
| propio   |      92 |        78 |             3 |           11 |    610.528 |              35.543 |             3.261 |           11.957 |

**Resumen por clase**

| clase   |   total |   limpias |   descartadas |   pendientes |
|:--------|--------:|----------:|--------------:|-------------:|
| mango   |      64 |        58 |             3 |            3 |
| manzana |       9 |         9 |             0 |            0 |
| banano  |      19 |        11 |             0 |            8 |

![Peores 6](../figuras/peores_6.png)

## Decisión propuesta
Descartar copias exactas (conservar una), archivos ilegibles y baja nitidez según mediana/5. Los umbrales se adaptan a cada fuente; si solo existe `propio`, equivalen al global. Las fuentes con menos de cinco imágenes usan el umbral global. Revisar extremos de brillo, ruido y quemados y corregir nombres. Las decisiones visuales quedan en revision_visual.csv. Los percentiles y la quinta parte son heurísticos; no se ha medido Dice en A1.

## Consecuencias
Limpias: 78; descartadas: 3; pendientes: 11.

Daniel recibe fotos_limpias.csv y sus rutas. Coordinar con Fernando que las 24 fotos anotadas no se pierdan silenciosamente; si una se descarta, acordar sustitución o excepción documentada.