import os, sys
print("=== START GEOMORFOLOGICO ===", flush=True)
from qgis.core import (
    QgsProject, QgsPrintLayout, QgsLayoutItemMap, QgsLayoutItemMapGrid,
    QgsLayoutItemPage, QgsLayoutSize, QgsLayoutPoint, QgsUnitTypes,
    QgsCoordinateReferenceSystem, QgsRectangle, QgsVectorLayer,
    QgsLayoutItemLegend, QgsLayoutItemScaleBar, QgsLayoutItemLabel,
    QgsLayoutItemPicture, QgsFillSymbol, QgsSingleSymbolRenderer,
    QgsCategorizedSymbolRenderer, QgsRendererCategory,
    QgsLayoutItemShape, QgsInvertedPolygonRenderer,
)
from qgis.PyQt.QtWidgets import QApplication
from qgis.PyQt.QtGui import QFont, QColor, QPen, QBrush

app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)

GDB = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\input\gdb_geomapa\Geomorfología_MAPA.gdb"
OUTPUT = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\output\geomorfologico"
EPSG_UTM = 32718; PAGE_SIZE = 420; MAP_SIZE = 360; MAP_TOP = 50; MAP_LEFT = 25
GRID_INTERVAL = 10000.0; CX = 290000; CY = 8750765; ESCALA = 324000

proyecto = QgsProject.instance()
proyecto.clear()
proyecto.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(EPSG_UTM))

# PALETA GEOMORFOLÓGICA ESTANDAR (tipo INGEMMET + convencionales)
# Familia Montaña: rosas/rojos/marrones
# Familia Colina: tonos más claros
# Vertientes: tonos tierra
# Planicies: amarillos/verdes claros
# Glaciar/agua: blanco-azul
COLORES_GEOM = {
    # MONTAÑAS (colores fuertes)
    "Montaña en roca intrusiva":                  "#E91E63",  # rosa fuerte
    "Montaña en roca volc\u00e1nica":              "#FF5722",  # rojo-naranja
    "Montaña en roca volcano-sedimentaria":       "#FF7043",
    "Montaña estructural en roca sedimentaria":   "#795548",  # marrón

    # COLINAS Y LOMADAS (tonos más claros)
    "Colina y lomada en roca intrusiva":          "#F48FB1",  # rosa claro
    "Colina y lomada en roca volc\u00e1nica":      "#FF8A65",  # naranja claro
    "Colina y lomada en roca volcano-sedimentaria":"#FFAB91",
    "Colina y lomada en roca sedimentaria":       "#D7CCC8",  # gris-beige
    "Colina y lomada ignimbr\u00edtica":           "#BCAAA4",  # gris-marrón

    # COLINAS (más claras aún)
    "Colina estructural en roca sedimentaria":    "#FFE0B2",  # beige
    "Colina en roca sedimentaria":                "#FFE0B2",
    "Colina en roca volcano-sedimentaria":        "#FFCCBC",
    "Colina en roca volc\u00e1nica":              "#FFAB91",

    # VERTIENTES (tonos tierra)
    "Vertiente o piedemonte aluvio-torrencial":   "#A1887F",  # marrón claro
    "Vertiente o piedemonte coluvio-deluvial":    "#8D6E63",  # marrón medio
    "Vertiente coluvial de detritos":             "#6D4C41",  # marrón oscuro

    # PLANICIES
    "Llanura o planicie aluvial":                 "#FFF9C4",  # amarillo claro
    "Terraza indiferenciada":                     "#FFE082",  # amarillo medio

    # GLACIAR / AGUA
    "Valle glaciar":                              "#B3E5FC",  # azul muy claro
    "Morrenas":                                    "#E1F5FE",  # azul blanquecino
    "Glaciar":                                      "#FFFFFF",  # blanco
    "Laguna y cuerpos de agua":                    "#4FC3F7",  # cyan
    "Cauce del r\u00edo":                          "#1976D2",  # azul fuerte

    # OTROS
    "Mantos de arena":                            "#FFE082",  # arena
    "Campo de dunas":                             "#FFD54F",  # duna
    "Faja litoral":                                "#80DEEA",  # cyan-playa
    "Dep\u00f3sito antr\u00f3pico":                 "#9E9E9E",  # gris concreto
}

# Orden jerarquizado para la leyenda
# (Montañas → Colinas y lomadas → Colinas → Vertientes → Planicies → Glaciar/Agua → Otros)
ORDEN_GEOM = [
    # MONTAÑAS
    "Montaña en roca intrusiva",
    "Montaña en roca volc\u00e1nica",
    "Montaña en roca volcano-sedimentaria",
    "Montaña estructural en roca sedimentaria",
    # COLINAS Y LOMADAS
    "Colina y lomada en roca intrusiva",
    "Colina y lomada en roca volc\u00e1nica",
    "Colina y lomada en roca volcano-sedimentaria",
    "Colina y lomada en roca sedimentaria",
    "Colina y lomada ignimbr\u00edtica",
    # COLINAS
    "Colina estructural en roca sedimentaria",
    "Colina en roca sedimentaria",
    "Colina en roca volcano-sedimentaria",
    "Colina en roca volc\u00e1nica",
    # VERTIENTES
    "Vertiente o piedemonte aluvio-torrencial",
    "Vertiente o piedemonte coluvio-deluvial",
    "Vertiente coluvial de detritos",
    # PLANICIES / TERRAZAS
    "Llanura o planicie aluvial",
    "Terraza indiferenciada",
    "Meseta volc\u00e1nica l\u00e1vica",
    # GLACIAR / CUERPOS DE AGUA
    "Valle glaciar",
    "Morrenas",
    "Glaciar",
    "Laguna y cuerpos de agua",
    "Cauce del r\u00edo",
    # OTROS
    "Mantos de arena",
    "Campo de dunas",
    "Faja litoral",
    "Dep\u00f3sito antr\u00f3pico",
]

# 1) Limite distrital
capa_lim = QgsVectorLayer(f"{GDB}|layername=LimiteDistrita_ExportFeature2", "Limite", "ogr")
sym = QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_color": "#000000", "outline_width": "2.0"})
capa_lim.setRenderer(QgsSingleSymbolRenderer(sym))
proyecto.addMapLayer(capa_lim, False)

# 2) Mascara
capa_masc = QgsVectorLayer(f"{GDB}|layername=LimiteDistrita_ExportFeature2", "Mascara", "ogr")
sym = QgsFillSymbol.createSimple({"color": "245,245,235,255", "outline_color": "#000000", "outline_width": "0.8"})
capa_masc.setRenderer(QgsInvertedPolygonRenderer(QgsSingleSymbolRenderer(sym)))
proyecto.addMapLayer(capa_masc, False)

# 3) Geomorfologia
capa_geom = QgsVectorLayer(f"{GDB}|layername=Lima_GEOMORFOLO_PairwiseClip", "Geomorfolog\u00eda", "ogr")
cats = []
for val in ORDEN_GEOM:
    if val in COLORES_GEOM:
        s = QgsFillSymbol.createSimple({"color": COLORES_GEOM[val], "outline_color": "#555555", "outline_width": "0.15"})
        cats.append(QgsRendererCategory(val, s, val))
capa_geom.setRenderer(QgsCategorizedSymbolRenderer("sub_uni", cats))
capa_geom.setOpacity(0.85)
proyecto.addMapLayer(capa_geom)

# Layout
half_size = 60000
extent = QgsRectangle(CX - half_size, CY - half_size, CX + half_size, CY + half_size)
print(f"Extent 120km x 120km, CX={CX}, CY={CY}", flush=True)

manager = proyecto.layoutManager()
prev = manager.layoutByName("Layout_Geomorfologico")
if prev: manager.removeLayout(prev)
layout = QgsPrintLayout(proyecto)
layout.setName("Layout_Geomorfologico")
manager.addLayout(layout)
pc = layout.pageCollection()
pg = QgsLayoutItemPage(layout)
pg.setPageSize(QgsLayoutSize(PAGE_SIZE, PAGE_SIZE, QgsUnitTypes.LayoutMillimeters))
if pc.pageCount() > 0: pc.page(0).setPageSize(pg.pageSize())
else: pc.addPage(pg)

# Titulo
lbl = QgsLayoutItemLabel(layout)
lbl.setText("MAPA GEOMORFOL\u00d3GICO - CUENCA DE HUARAL")
f = QFont("Times New Roman", 20); f.setBold(True); lbl.setFont(f)
lbl.setFontColor(QColor(0,0,0)); lbl.adjustSizeToText()
lbl.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 115, 6, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(lbl)

# Subtitulo
sub = QgsLayoutItemLabel(layout)
sub.setText("Mapa N.\u00b0 2  |  WGS84 / UTM Zona 18S  |  Geoformas (sub_uni)")
f = QFont("Times New Roman", 9); f.setItalic(True); sub.setFont(f)
sub.setFontColor(QColor(60,60,60)); sub.adjustSizeToText()
sub.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 115, 18, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(sub)

# Marco
frame = QgsLayoutItemShape(layout)
frame.setShapeType(QgsLayoutItemShape.Rectangle)
frame.attemptMove(QgsLayoutPoint(MAP_LEFT-2, MAP_TOP-2, QgsUnitTypes.LayoutMillimeters))
frame.attemptResize(QgsLayoutSize(MAP_SIZE+4, MAP_SIZE+4, QgsUnitTypes.LayoutMillimeters))
frame.setPen(QPen(QColor(0,0,0), 2.0)); frame.setBrush(QBrush(QColor(245,245,235)))
layout.addLayoutItem(frame)

mapa = QgsLayoutItemMap(layout)
mapa.attemptResize(QgsLayoutSize(MAP_SIZE, MAP_SIZE, QgsUnitTypes.LayoutMillimeters))
mapa.attemptMove(QgsLayoutPoint(MAP_LEFT, MAP_TOP, QgsUnitTypes.LayoutMillimeters))
mapa.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(EPSG_UTM))
layout.addLayoutItem(mapa)
mapa.setExtent(extent)
mapa.setBackgroundColor(QColor(245, 245, 235))

grid = QgsLayoutItemMapGrid("Grilla", mapa)
grid.setEnabled(True); grid.setStyle(QgsLayoutItemMapGrid.Cross)
grid.setIntervalX(GRID_INTERVAL); grid.setIntervalY(GRID_INTERVAL)
grid.setGridLineColor(QColor(100,100,100)); grid.setGridLineWidth(0.15)
grid.setCrossLength(2.0); grid.setAnnotationEnabled(True)
grid.setAnnotationPrecision(0); grid.setAnnotationFont(QFont("Arial", 8))
grid.setAnnotationFontColor(QColor(50,50,50))
grid.setAnnotationFormat(QgsLayoutItemMapGrid.Decimal)
mapa.grids().addGrid(grid)

leyenda = QgsLayoutItemLegend(layout); leyenda.setTitle("Unidades Geomorfol\u00f3gicas")
leyenda.updateLegend()
leyenda.attemptResize(QgsLayoutSize(70, 75, QgsUnitTypes.LayoutMillimeters))
leyenda.attemptMove(QgsLayoutPoint(MAP_LEFT + 5, MAP_TOP + 5, QgsUnitTypes.LayoutMillimeters))
leyenda.setBackgroundEnabled(True); leyenda.setBackgroundColor(QColor(255,255,255,220))
leyenda.setFrameEnabled(True); leyenda.setFrameStrokeColor(QColor(0,0,0))
layout.addLayoutItem(leyenda)

bar = QgsLayoutItemScaleBar(layout)
bar.setStyle("Single Box"); bar.setLinkedMap(mapa)
bar.setUnits(QgsUnitTypes.DistanceKilometers); bar.setUnitLabel("km")
bar.setNumberOfSegments(3); bar.setNumberOfSubdivisions(2)
bar.setFont(QFont("Arial", 9)); bar.setHeight(3.5)
bar.setUnitsPerSegment(20)
bar.attemptMove(QgsLayoutPoint(MAP_LEFT + 5, MAP_TOP + MAP_SIZE - 15, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(bar)

flecha = QgsLayoutItemPicture(layout)
flecha.setPicturePath(r"C:\OSGeo4W\apps\qgis\svg\arrows\NorthArrow_01.svg")
flecha.setLinkedMap(mapa)
flecha.attemptResize(QgsLayoutSize(20, 20, QgsUnitTypes.LayoutMillimeters))
flecha.attemptMove(QgsLayoutPoint(MAP_LEFT + MAP_SIZE - 26, MAP_TOP + 3, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(flecha)

for nombre_d, x, y in [("HUARAL", 266000, 8745000), ("CHANCAY", 250000, 8730000), ("AUCALLAMA", 275000, 8725000)]:
    lbl = QgsLayoutItemLabel(layout); lbl.setText(nombre_d)
    fd = QFont("Arial", 12); fd.setBold(True); lbl.setFont(fd)
    lbl.setFontColor(QColor(0,0,0)); lbl.adjustSizeToText()
    px = MAP_LEFT + (x - extent.xMinimum()) / (extent.xMaximum() - extent.xMinimum()) * MAP_SIZE - 15
    py = MAP_TOP + (extent.yMaximum() - y) / (extent.yMaximum() - extent.yMinimum()) * MAP_SIZE - 3
    lbl.attemptMove(QgsLayoutPoint(px, py, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(lbl)

# Pie
pie = QgsLayoutItemLabel(layout)
pie.setText("Fuente: Elaboraci\u00f3n propia a partir de capa de Geomorfolog\u00eda (pairwise clip). Proyecci\u00f3n: WGS84 / UTM Zona 18S.")
f = QFont("Arial", 7); f.setItalic(True); pie.setFont(f)
pie.setFontColor(QColor(80,80,80)); pie.adjustSizeToText()
pie.attemptMove(QgsLayoutPoint(25, PAGE_SIZE - 4, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(pie)

layout.refresh()
qgz_path = os.path.join(OUTPUT, "mapa_geomorfologico.qgz")
proyecto.write(qgz_path)
print(f"=== Saved to {qgz_path} ===", flush=True)


