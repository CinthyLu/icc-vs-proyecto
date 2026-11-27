# ADR-01 — Inventario del núcleo

**Estado:** inventario ejecutado; confirmar con el equipo las cantidades reales si difieren del Spike 2.

## Contexto
El docente congeló la adquisición. El Spike 2 indica 88 fotos propias (56 mango, 18 manzana, 14 banano). La carpeta contiene 286 imágenes; 92 del núcleo y 194 fuera del alcance.

## Opciones
Exigir exactamente los conteos del PDF o inventariar todas las fotos propias disponibles de las tres clases. Se adopta provisionalmente la segunda opción para no bloquear A1 ni descartar fotos arbitrariamente. No se comparó rendimiento de segmentación.

## Evidencia
La tabla de inventario compara las fotografías previstas y encontradas.

| clase   |   referencia_spike |   encontradas |   diferencia |
|:--------|-------------------:|--------------:|-------------:|
| mango   |                 56 |            64 |            8 |
| manzana |                 18 |             9 |           -9 |
| banano  |                 14 |            19 |            5 |

Nombres inválidos: 0. Copias MD5 adicionales: 0.

![Inventario](../figuras/inventario.png)

## Decisión
Conservar las tres clases y corregir nombres inválidos sin inventar metadatos. Mantener trazabilidad de todas las imágenes del núcleo, documentar las diferencias con el PDF y entregar a A2 únicamente las reales limpias. La cifra congelada definitiva debe acordarse con el equipo.

## Consecuencias
A2 divide las fotos limpias 70/15/15 y aumenta solo entrenamiento. El objetivo de 100 por clase es posterior; aquí no se genera augmentation. Las clases con cero o pocas fotos deben revisarse antes de dividir.