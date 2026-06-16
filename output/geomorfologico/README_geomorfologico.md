# Mapa N.° 2 — Geomorfológico de la Cuenca de Huaral

## Propósito
Mostrar la distribución espacial de las unidades geomorfológicas (geoformas) en la Cuenca de Huaral según la clasificación del INGEMMET (Instituto Geológico Minero y Metalúrgico del Perú). La variable categórica es la sub-unidad geomorfológica (campo `sub_uni`).

## Datos fuente
- **Origen**: `input/SHAPE- OT/Geomorfología_MAPA/Geomorfología_MAPA.gdb`
- **Capa**: `Lima_GEOMORFOLO_PairwiseClip` (428 features polígono, CRS UTM 18S, filtrada a la región Lima)
- **Campo de clasificación**: `sub_uni` (sub-unidad geomorfológica)
- **Atribución**: "Elaboración propia a partir de capa de Geomorfología (pairwise clip)"

## Esquema de color: CONVENCIONES GEOMORFOLÓGICAS TIPO INGEMMET

Se adoptó la convención cromática usada en los mapas geomorfológicos del Perú (INGEMMET), con familias cromáticas por tipo de geoforma:

| Familia | Tonos | Hex ejemplos | Justificación |
|---------|-------|-------------|---------------|
| **Montañas** | Rosas/rojos/marrones fuertes | #E91E63, #FF5722, #795548 | Geoformas mayores en roca consolidada: colores intensos |
| **Colinas y lomadas** | Rosas/naranjas/beiges claros | #F48FB1, #FF8A65, #D7CCC8 | Geoformas menores: tonos más suaves |
| **Colinas estructurales** | Beiges/dorados | #FFE0B2 | Tonos tierra medios |
| **Vertientes** | Marrones en degradé | #A1887F → #6D4C41 | Depósitos de ladera: tonos terrosos oscuros |
| **Planicies/Terrazas** | Amarillos/verdes claros | #FFF9C4, #FFE082 | Zonas bajas con sedimentos: tonos arena |
| **Valle glaciar/Morrenas** | Azul muy claro/blanco | #B3E5FC, #E1F5FE | Acción glaciar: tonos gélidos |
| **Glaciar** | Blanco | #FFFFFF | Hielo permanente |
| **Cuerpos de agua** | Cyan/azul | #4FC3F7, #1976D2 | Convención hidrográfica |
| **Mantos/Campos de arena** | Amarillo-arena | #FFE082, #FFD54F | Depósitos eólicos |
| **Faja litoral** | Cyan-playa | #80DEEA | Zona costera: turquesa claro |
| **Depósito antrópico** | Gris concreto | #9E9E9E | Modificación humana |

### Paleta aplicada (27 categorías)
| Categoría | Color | Hex |
|-----------|-------|-----|
| Montaña en roca intrusiva | 🟣 rosa fuerte | #E91E63 |
| Montaña en roca volcánica | 🟠 rojo-naranja | #FF5722 |
| Montaña en roca volcano-sedimentaria | 🟠 naranja claro | #FF7043 |
| Montaña estructural en roca sedimentaria | 🟤 marrón | #795548 |
| Colina y lomada en roca intrusiva | 🌸 rosa claro | #F48FB1 |
| Colina y lomada en roca volcánica | 🟠 salmón | #FF8A65 |
| Colina y lomada en roca volcano-sedimentaria | 🟠 durazno | #FFAB91 |
| Colina y lomada en roca sedimentaria | ⬜ beige | #D7CCC8 |
| Colina y lomada ignimbrítica | 🟤 gris-marrón | #BCAAA4 |
| Colina estructural en roca sedimentaria | 🟡 beige claro | #FFE0B2 |
| Colina en roca sedimentaria | 🟡 beige | #FFE0B2 |
| Colina en roca volcano-sedimentaria | 🟠 melocotón | #FFCCBC |
| Colina en roca volcánica | 🟠 durazno | #FFAB91 |
| Vertiente o piedemonte aluvio-torrencial | 🟤 marrón claro | #A1887F |
| Vertiente o piedemonte coluvio-deluvial | 🟤 marrón medio | #8D6E63 |
| Vertiente coluvial de detritos | 🟤 marrón oscuro | #6D4C41 |
| Llanura o planicie aluvial | 🟡 amarillo claro | #FFF9C4 |
| Terraza indiferenciada | 🟡 amarillo medio | #FFE082 |
| Meseta volcánica lávica | 🟠 naranja-rojo | #CD853F |
| Valle glaciar | 🔵 azul muy claro | #B3E5FC |
| Morrenas | 🔵 azul blanquecino | #E1F5FE |
| Glaciar | ⬜ blanco | #FFFFFF |
| Laguna y cuerpos de agua | 🔵 cyan | #4FC3F7 |
| Cauce del río | 🔵 azul fuerte | #1976D2 |
| Mantos de arena | 🟡 arena | #FFE082 |
| Campo de dunas | 🟡 duna | #FFD54F |
| Faja litoral | 🔵 turquesa claro | #80DEEA |
| Depósito antrópico | ⚪ gris | #9E9E9E |

## Estructura del mapa

### Capas
| # | Capa | Fuente | Render | Visible |
|---|------|--------|--------|---------|
| 1 | `Limite` | GDB `LimiteDistrita_ExportFeature2` | SingleSymbol (outline 2.0px) | ✅ |
| 2 | `Mascara` | GDB `LimiteDistrita_ExportFeature2` | InvertedPolygon (dim fuera) | ✅ |
| 3 | `Geomorfología` | GDB `Lima_GEOMORFOLO_PairwiseClip` | Categorized (27 cats) | ✅ |

### Jerarquía de la leyenda
Las 27 categorías se agrupan en 7 bloques visuales en este orden:

1. **MONTAÑAS** (4 sub-unidades) — geoformas mayores
2. **COLINAS Y LOMADAS** (5 sub-unidades) — geoformas medianas
3. **COLINAS** (4 sub-unidades) — geoformas menores
4. **VERTIENTES** (3 sub-unidades) — depósitos de ladera
5. **PLANICIES / TERRAZAS** (3 sub-unidades) — zonas bajas
6. **GLACIAR / CUERPOS DE AGUA** (5 sub-unidades) — agua y hielo
7. **OTROS** (3 sub-unidades) — depósitos eólicos, costa, antrópico

## Elementos del layout
- **Título**: "MAPA GEOMORFOLÓGICO - CUENCA DE HUARAL" (Times New Roman 20pt bold)
- **Subtítulo**: "Mapa N.° 2 | WGS84 / UTM Zona 18S | Geoformas (sub_uni)" (Times 9pt italic)
- **Leyenda**: "Unidades Geomorfológicas" — 27 categorías en orden jerárquico (arriba-izquierda)
- **Escala gráfica**: Single Box, 3 segmentos × 20km = 60km (abajo-izquierda)
- **Norte**: NorthArrow_01.svg, 20×20mm (arriba-derecha)
- **Pie de fuente**: "Fuente: Elaboración propia a partir de capa de Geomorfología (pairwise clip). Proyección: WGS84 / UTM Zona 18S."

## Decisiones técnicas

1. **Convención INGEMMET**: Los colores siguen la convención usada en los mapas geomorfológicos del Perú (montañas=rojos, planicies=amarillos, glaciar=blanco). Esto facilita la lectura a geólogos y profesionales familiarizados con esta cartografía.

2. **27 categorías en una sola capa**: Aunque hay muchas categorías, se optó por mostrarlas todas (sin agrupar) para no perder información. La jerarquización se logra mediante el orden de las categorías en la leyenda (de mayor a menor geoforma).

3. **"Cauce del río" en color azul fuerte #1976D2**: Aunque se solapa con el mapa hidrológico, se incluye aquí para coherencia visual de la unidad geomorfológica "cauce" como tal.

4. **"Depósito antrópico" en gris concreto #9E9E9E**: Distingue claramente zonas intervenidas por el humano del resto de geoformas naturales.

5. **Sin curvas de nivel (P2 no aplicado)**: No se contaba con shapefile de hipsometría/curvas de nivel en el set de datos. Si se añadiera en el futuro, sería una capa de fondo valiosa.

## Problemas conocidos (P0 pendiente)

- 🔴 El "Límite Distrital" del GDB solo cubre 3 distritos, no la cuenca completa.
- 🟡 27 categorías en leyenda — denso pero necesario para no perder información.

## Script de regeneración
```cmd
cmd /c "C:\OSGeo4W\bin\python-qgis.bat create_geomorfologico.py"
cmd /c "C:\OSGeo4W\bin\python-qgis.bat export_qgz.py mapa_geomorfologico.qgz Layout_Geomorfologico"
```
