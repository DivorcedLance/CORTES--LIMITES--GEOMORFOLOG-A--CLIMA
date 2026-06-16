# Mapa N.° 1 — Climático de la Cuenca de Huaral

## Propósito
Mostrar la distribución espacial de los tipos climáticos en la Cuenca de Huaral según el sistema de clasificación Köppen-Geiger adaptado al Perú. La variable categórica es el código climático (campo `CODIGO`).

## Datos fuente
- **Origen**: `input/SHAPE- OT/Geomorfología_MAPA/Geomorfología_MAPA.gdb`
- **Capa**: `clasif_clima_19_PairwiseClip` (9 features polígono, CRS UTM 18S)
- **Campo de clasificación**: `CODIGO`
- **Atribución**: "Elaboración propia a partir de capa de Clasificación Climática (pairwise clip)"

## Esquema de color: KÖPPEN-GEIGER

Se adoptó el sistema internacional de clasificación climática Köppen-Geiger, con adaptación cromática estándar:

| Grupo | Tipo | Color | Hex | Justificación |
|-------|------|-------|-----|---------------|
| **B** | Árido | Gama ocres/marrones | - | Convención WMO: tonos cálidos = zonas secas |
| **C** | Templado | Verde medio | #7FB069 | Verde indica zonas con estación cálida |
| **D** | Frío | Violeta / azul-violeta | #5B7DB1, #8B6BB1 | Tonos fríos = zonas boreales/altas |
| **E** | Polar | Gris claro | #B8B8B8 | Sin vegetación, tonos neutros |
| **Glaciar** | Nieve/hielo | Blanco | #FFFFFF | Universal: blanco = hielo |
| **Loma** | Vegetación costera | Verde claro | #A8D5A8 | Convención para ecorregión Loma (Perú) |

### Paleta aplicada
| Código | Color | Hex | Categoría Köppen |
|--------|-------|-----|------------------|
| `B (i) C'` | 🟡 mostaza oscuro | #D49B27 | Árido frío |
| `B (o , i) C'` | 🟠 ocre | #B07000 | Árido semi-frío |
| `B (r) D'` | 🟤 marrón oscuro | #8B5A00 | Árido templado |
| `C (i) C'` | 🟢 verde medio | #7FB069 | Templado frío |
| `D (i) B'` | 🟣 violeta | #8B6BB1 | Frío árido |
| `D (i) C'` | 🔵 azul-violeta | #5B7DB1 | Frío templado |
| `E (d) B'` | ⚪ gris claro | #B8B8B8 | Polar árido |
| `Glaciar` | ⬜ blanco | #FFFFFF | Nieve/hielo permanente |
| `Loma` | 🟢 verde claro | #A8D5A8 | Vegetación de neblinas costeras |

## Estructura del mapa

### Capas
| # | Capa | Fuente | Render | Visible |
|---|------|--------|--------|---------|
| 1 | `Limite` | GDB `LimiteDistrita_ExportFeature2` | SingleSymbol (outline 2.0px) | ✅ |
| 2 | `Mascara` | GDB `LimiteDistrita_ExportFeature2` | InvertedPolygon (dim fuera) | ✅ |
| 3 | `Clima` | GDB `clasif_clima_19_PairwiseClip` | Categorized (9 cats) | ✅ |

### Orden de capas (panel)
1. **Limite** (al fondo, no se ve en leyenda)
2. **Mascara** (sobre limite, no se ve en leyenda)
3. **Clima** (encima, en leyenda)

## Elementos del layout
- **Título**: "MAPA CLIMÁTICO - CUENCA DE HUARAL" (Times New Roman 20pt bold)
- **Subtítulo**: "Mapa N.° 1 | WGS84 / UTM Zona 18S | Sistema Köppen-Geiger adaptado al Perú" (Times 9pt italic)
- **Leyenda**: "Clasificación Climática" — 9 categorías en orden jerárquico
- **Escala gráfica**: Single Box, 3 segmentos × 20km = 60km (abajo-izquierda)
- **Norte**: NorthArrow_01.svg, 20×20mm (arriba-izquierda)
- **Grilla**: 10km, cruz, anotaciones UTM en Arial 11pt bold
- **Ciudades etiquetadas**: HUARAL, CHANCAY, AUCALLAMA
- **Pie de fuente**: "Fuente: Elaboración propia a partir de capa de Clasificación Climática (pairwise clip). Proyección: WGS84 / UTM Zona 18S."

## Decisiones técnicas

1. **Marco de referencia Köppen-Geiger**: Se eligió por ser el sistema universalmente aceptado para clasificación climática. La adaptación al Perú sigue el patrón usado por SENAMHI.

2. **Paleta cálida→fría**: El degradado cromático sigue la convención WMO (cálidos=árido, fríos=polar) para que el lector asocie intuitivamente el color con el tipo de clima.

3. **Límite y máscara desde el GDB**: Se usan las features de `LimiteDistrita_ExportFeature2` (3 distritos) con InvertedPolygonRenderer para la máscara. Esta técnica funciona correctamente en este QGIS (a diferencia de memory layers o GeoPackages que no renderizan).

4. **Orden de leyenda jerárquico**: Las 9 categorías se ordenan de árido (B) a polar (E), siguiendo el código Köppen.

## Problemas conocidos (P0 pendiente)

- 🔴 El "Límite Distrital" del GDB solo cubre 3 distritos (Huaral, Chancay, Aucallama). NO incluye la zona NE de la cuenca. La cuenca real requiere calcular la unión de los polígonos climáticos.
- 🟡 Categoría "B (o , i) C'" tiene espacio extra después de la coma — error tipográfico heredado del dataset original.

## Script de regeneración
```cmd
cmd /c "C:\OSGeo4W\bin\python-qgis.bat create_climatico.py"
cmd /c "C:\OSGeo4W\bin\python-qgis.bat export_qgz.py mapa_climatico.qgz Layout_Climatico"
```
