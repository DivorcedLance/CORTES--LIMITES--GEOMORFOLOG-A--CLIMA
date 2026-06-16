# Mapa N.° 4 — Hidrogeológico de la Cuenca de Huaral

## Propósito
Mostrar la distribución de las unidades hidrogeológicas en la Cuenca de Huaral según la clasificación nacional. Las unidades representan la capacidad de almacenamiento y transmisión de agua subterránea, clasificadas en Acuíferos, Acuitardos y Acuifugos.

## Datos fuente
- **Origen**: `input/downloads/hidrogeologico/Hidrogeologia_Nacional_geogpsperu_SuyoPomalia_931381206.shp`
- **Capa**: Hidrogeología Nacional del Perú (6,798 features polígono, CRS EPSG:32718 UTM 18S)
- **Campo de clasificación**: `CLAS_HICRO` (clasificación hidrogeológica)
- **Filtrado aplicado**: subset string con bbox del convex hull de la cuenca + buffer 500m
- **Atribución**: "Hidrogeología Nacional del Perú"

## Esquema de color: ESTÁNDAR HIDROGEOLÓGICO INTERNACIONAL

Se adoptó la convención cromática usada por la USGS (United States Geological Survey) y organismos internacionales para cartografía hidrogeológica, con la siguiente lógica:

| Grupo | Color | Hex base | Justificación |
|-------|-------|----------|---------------|
| **Acuíferos porosos** | Azul claro → oscuro | #64B5F6 → #1565C0 | Azul = agua subterránea. Más oscuro = mayor productividad |
| **Acuíferos fisurados** | Teal / verde-azul | #26A69A, #4DB6AC, #00897B | Diferente gama que porosos para indicar tipo de acuífero |
| **Acuífero kárstico** | Púrpura | #7E57C2 | Caliza/karst: convención única por su naturaleza especial |
| **Acuitardos** | Rosa / magenta | #EC407A, #F06292, #F48FB1, #AD1457, #C2185B | Tonos cálidos indican baja permeabilidad (contraste con azul = permeable) |
| **Acuifugos** | Gris oscuro | #424242 | Impermiable, sin utilidad acuífera: tono neutro oscuro |
| **Lagunas** | Cyan claro | #4FC3F7 | Agua superficial: convención hidrográfica estándar |

### Justificación del esquema
- **Acuíferos = azules**: El azul es el color universal del agua. Tonos más oscuros indican mayor productividad (Acuífero Poroso Consolidado Alta > Media).
- **Acuitardos = rosas**: Rosa/magenta contrasta con el azul y comunica "limitación" — el agua está presente pero no es extraíble eficientemente.
- **Acuifugos = gris oscuro**: Sin interés hidrogeológico: tono neutro que no distrae.
- **Fisurados ≠ porosos**: Los acuíferos fisurados usan gama teal (verde-azul) para distinguirse de los porosos (azul puro). La fisura requiere otro tipo de explotación.

### Paleta aplicada (13 categorías)

| Categoría | Color | Hex | Grupo |
|-----------|-------|-----|-------|
| Acuífero Poroso No Consolidado Alta | 🔵 azul fuerte | #1565C0 | Acuífero |
| Acuífero Poroso No Consolidado Media | 🔵 azul claro | #64B5F6 | Acuífero |
| Acuífero Fisurado Volcánico | 🟢 teal | #26A69A | Acuífero |
| Acuífero Fisurado Volcánico Sedimentario | 🟢 teal claro | #4DB6AC | Acuífero |
| Acuífero Fisurado Sedimentario | 🟢 teal oscuro | #00897B | Acuífero |
| Acuífero Fisurado Karstico | 🟣 púrpura | #7E57C2 | Acuífero |
| Acuitardo Sedimentario | 🌸 rosa fuerte | #EC407A | Acuitardo |
| Acuitardo Volcánico | 🌸 rosa medio | #F06292 | Acuitardo |
| Acuitardo Volcánico Sedimentario | 🌸 rosa claro | #F48FB1 | Acuitardo |
| Acuitardo Metamórfico | 🌸 magenta oscuro | #AD1457 | Acuitardo |
| Acuitardo Intrusivo | 🌸 magenta | #C2185B | Acuitardo |
| Acuifugo Metamórfico | ⚫ gris oscuro | #424242 | Acuifugo |
| Laguna | 🔵 cyan | #4FC3F7 | Otro |

## Estructura del mapa

### Capas
| # | Capa | Fuente | Render | Visible |
|---|------|--------|--------|---------|
| 1 | `Hidrogeología` | SHP Nacional (filtrado bbox) | Categorized (13 cats) | ✅ en toda el área |
| 2 | `Mascara` | GeoPackage (Hull Cuenca) | SingleSymbol dim | ❌ **no renderiza** (P0) |
| 3 | `Límite de Cuenca` | GeoPackage (Cuenca completa) | SingleSymbol outline 2.5px | ❌ **no renderiza** (P0) |

### Jerarquía de la leyenda
Las 13 categorías se agrupan en 4 bloques:

1. **ACUÍFEROS** (6 sub-unidades) — alta permeabilidad, agua extraíble
2. **ACUITARDOS** (5 sub-unidades) — permeabilidad limitada
3. **ACUIFUGOS** (1 sub-unidad) — impermeable
4. **OTROS** (1: Laguna) — agua superficial

### Orden de la leyenda
Acuíferos Porosos (Alta → Media) → Acuíferos Fisurados → Acuitardos → Acuifugos → Laguna

## Elementos del layout
- **Título**: "MAPA HIDROGEOLÓGICO - CUENCA DE HUARAL" (Times New Roman 20pt bold)
- **Subtítulo**: "Mapa N.° 4 | WGS84 / UTM Zona 18S | Unidades Hidrogeológicas (CLAS_HICRO)" (Times 9pt italic)
- **Leyenda**: "Unidades Hidrogeológicas" — 13 categorías jerarquizadas (arriba-izquierda)
- **Escala gráfica**: Single Box, 3 segmentos × 20km = 60km (abajo-izquierda)
- **Norte**: NorthArrow_01.svg, 20×20mm (arriba-derecha)
- **Pie de fuente**: "Fuente: Hidrogeología Nacional del Perú. Proyección: WGS84 / UTM Zona 18S."

## Decisiones técnicas

1. **Esquema USGS/Internacional**: Se adoptó la convención cromática usada por la USGS y organismos internacionales (IGRAC, UNESCO) para cartografía hidrogeológica. La lógica: azul = permeable (acuífero), rosa = semipermeable (acuitardo), gris = impermeable (acuifugo).

2. **Diferenciación Acuíferos porosos vs fisurados**: Los porosos usan azul puro (indicando sedimentos sueltos con permeabilidad granular), los fisurados usan teal/verde-azul (indicando roca fracturada con permeabilidad secundaria). Esta distinción es fundamental para la gestión del recurso hídrico.

3. **"Acuífero Fisurado Karstico" en púrpura**: El karst es un caso especial (caliza disuelta con conductos). El púrpura lo distingue claramente de los otros fisurados.

4. **"Acuifugo Metamórfico" en gris oscuro #424242**: Más oscuro que el fondo crema para que sea visible, pero neutro para que no distraiga del resto de unidades productivas.

5. **Opacidad 0.7**: Se usa para permitir ver las capas debajo si se añadieran (curvas de nivel, vialidad). Con opacidad 1.0, la hidrogeología taparía todo.

6. **Título "Hidrogeológico" vs "Hidrogeología"**: Se mantuvo "Hidrogeológico" por consistencia con el nombre del mapa ("Mapa Hidrogeológico"). En rigor, la capa es "Unidades Hidrogeológicas" del INGEMMET/ANA.

## Problemas conocidos (P0 pendiente)

- 🔴 **CRÍTICO — Mascara y Límite no se renderizan**: La hidrogeología se muestra en TODA el área del mapa, no acotada a la cuenca. Mismo problema que el hidrológico: memory layers y GeoPackages no renderizan en este entorno QGIS.
- 🔴 **Límite cubre solo 3 distritos** en lugar de la cuenca completa.
- 🟡 6,798 features cargados (filtrados por bbox de convex hull) — pesado.
- 🟡 "Acuífero Fisurado Volcánico" (#ff7f0e original) y "Acuífero Fisurado Volcánico Sedimentario" (#ff9f40 original) tenían colores casi idénticos — corregido a teal (#26A69A vs #4DB6AC).
- 🟡 "Acuifugo Metamórfico" original en gris claro (#c0c0c0) se confundía con el fondo — corregido a gris oscuro (#424242).

## Posibles mejoras futuras
- Añadir capa de pozos inventariados (INGEMMET/ANA) como puntos
- Añadir capa de manantiales si existe
- Complementar con análisis de vulnerabilidad intrínseca (DRASTIC)
- Añadir curvas de nivel como capa de fondo

## Script de regeneración
```cmd
cmd /c "C:\OSGeo4W\bin\python-qgis.bat create_geologico.py"
cmd /c "C:\OSGeo4W\bin\python-qgis.bat export_qgz.py mapa_geologico.qgz Layout_Geologico"
```
