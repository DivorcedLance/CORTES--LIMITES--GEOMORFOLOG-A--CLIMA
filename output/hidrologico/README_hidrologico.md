# Mapa N.° 3 — Hidrológico de la Cuenca de Huaral

## Propósito
Mostrar la red hidrográfica (ríos y quebradas) de la Cuenca de Huaral. La red proviene del inventario nacional de la INDECI (Instituto Nacional de Defensa Civil del Perú) y permite visualizar la distribución espacial de los drenajes principales que atraviesan la cuenca.

## Datos fuente
- **Origen**: `input/SHAPE- OT/Rios_y_Quebradas_INDECI_geogpsperu_SuyoPomalia/Rios_y_Quebradas_INDECI_geogpsperu_SuyoPomalia.shp`
- **Capa**: Ríos y quebradas del Perú (3,787 features línea, CRS EPSG:4326 WGS84 geográficas)
- **Atributos**: `objectid`, `rasgo_prin` (rasgo principal), `rasgo_secu` (rasgo secundario), `nombre`, `id_dpto` (id departamento), `st_length_`, `correo`
- **Filtrado aplicado**: subset string con bbox del convex hull de la cuenca + buffer 500m
- **Atribución**: "INDECI - Inventario Nacional de Ríos y Quebradas del Perú"

## Esquema de color: ANA / HIDRICOS DEL PERÚ

Se adoptó la convención cromática de la Autoridad Nacional del Agua (ANA) y del Sistema Nacional de Información de Recursos Hídricos:

| Elemento | Color | Hex | Grosor | Justificación |
|----------|-------|-----|--------|---------------|
| Ríos y quebradas | Azul cobalto | #0D47A1 | 0.7 mm | Estándar ANA/HIDRICOS para cursos de agua principales |

### Justificación cromática
- **Azul cobalto #0D47A1** (Material Design Blue 900): Color institucional usado por ANA y MINAGRI en cartografía hídrica peruana. Diferencia claramente del fondo crema (245,245,235) y de los demás elementos del mapa.
- **Grosor 0.7 mm**: Suficientemente visible sin dominar visualmente. Permite ver la jerarquía de la red sin saturar.

## Estructura del mapa

### Capas
| # | Capa | Fuente | Render | Visible |
|---|------|--------|--------|---------|
| 1 | `Ríos y quebradas` | SHP INDECI (filtrado) | SingleSymbol línea azul | ✅ en toda el área |
| 2 | `Mascara` | GeoPackage (Hull Cuenca) | SingleSymbol dim | ❌ **no renderiza** (P0) |
| 3 | `Límite de Cuenca` | GeoPackage (Cuenca completa) | SingleSymbol outline 2.5px | ❌ **no renderiza** (P0) |

### Orden de capas (panel)
1. **Ríos y quebradas** (debajo)
2. **Mascara** (intentado: encima de los datos)
3. **Límite de Cuenca** (intentado: encima de la máscara)

## Elementos del layout
- **Título**: "MAPA HIDROLÓGICO - CUENCA DE HUARAL" (Times New Roman 20pt bold)
- **Subtítulo**: "Mapa N.° 3 | WGS84 / UTM Zona 18S | Red Hidrográfica (INDECI)" (Times 9pt italic)
- **Leyenda**: "Red Hidrográfica" — Ríos y quebradas + Límite de Cuenca (abajo-izquierda)
- **Escala gráfica**: Single Box, 3 segmentos × 20km = 60km (abajo-izquierda)
- **Norte**: NorthArrow_01.svg, 20×20mm (arriba-derecha)
- **Pie de fuente**: "Fuente: INDECI - Inventario Nacional de Ríos y Quebradas del Perú. Proyección: WGS84 / UTM Zona 18S."

## Decisiones técnicas

1. **Fuente INDECI sobre ANA**: Se eligió la capa INDECI porque tiene mejor cobertura en el área (11+ features en la cuenca) vs la capa ANA que solo tenía 2-3. La INDECI incluye quebradas que la ANA no registra.

2. **CRS EPSG:4326 → UTM 18S**: La capa viene en geográficas. QGIS reproyecta automáticamente al renderizar con el CRS del proyecto (EPSG:32718).

3. **Filtrado por bbox del convex hull**: Se usa el convex hull de la cuenca (WKT = 1,261 chars) en el subset string, en lugar de la geometría completa (WKT = 303,751 chars que excede límites de expresión). El convex hull es más simple y cabe en una expresión.

4. **Sin diferenciación por orden de Strahler**: El campo `ORDEN` no existe en el SHP INDECI. Si existiera, se aplicaría CategorizedSymbolRenderer con grosores: orden 1=0.4mm, 2=0.6mm, 3=0.8mm, 4+=1.2mm.

5. **Sin capa de lagunas**: No se incluyó porque el GDB principal no tiene una capa de cuerpos de agua separada en el subset de Huaral. Si se añadiera la capa nacional de lagunas (IGN/INEI), sería valiosa para complementar.

## Problemas conocidos (P0 pendiente)

- 🔴 **CRÍTICO — Mascara y Límite no se renderizan**: Los ríos se muestran en TODA el área del mapa, no acotados a la cuenca. Esto se debe a que las memory layers y GeoPackages no renderizan en este entorno QGIS (a diferencia de la técnica InvertedPolygonRenderer sobre GDB que sí funciona en clim/geomorf).
- 🔴 **Límite cubre solo 3 distritos** (Huaral, Chancay, Aucallama) en lugar de la cuenca completa.
- 🟡 Red hidrográfica se ve "pobre" — solo ~11 ríos en la cuenca (filtrados de 3,787 nacionales).
- 🟡 Sin diferenciación por orden de Strahler (campo no disponible).
- 🟡 Sin capa de lagunas ni cuerpos de agua.

## Posibles mejoras futuras
- Añadir capa de lagunas (probable en el GDB principal o en la capa nacional de cuerpos de agua)
- Usar el campo `ORDEN` si se encuentra en otra fuente (ANA, MINAM)
- Combinar con ríos del MINAM/ANA para mayor densidad de red
- Añadir capa de sub-cuencas tributarias

## Script de regeneración
```cmd
cmd /c "C:\OSGeo4W\bin\python-qgis.bat create_hidrologico.py"
cmd /c "C:\OSGeo4W\bin\python-qgis.bat export_qgz.py mapa_hidrologico.qgz Layout_Hidrologico"
```
