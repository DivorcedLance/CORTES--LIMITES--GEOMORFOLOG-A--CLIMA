import os, sys
print("=== START CLIMATICO ===", flush=True)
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
OUTPUT = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\output\climatico"
EPSG_UTM = 32718; PAGE_SIZE = 420; MAP_SIZE = 360; MAP_TOP = 50; MAP_LEFT = 25
GRID_INTERVAL = 10000.0; CX = 290000; CY = 8750765; ESCALA = 324000

proyecto = QgsProject.instance()
proyecto.clear()
proyecto.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(EPSG_UTM))

# PALETA KÖPPEN-GEIGER ESTANDAR
# B (árido) = ocres/marrones, C (templado) = verdes, D (frío) = violetas/azules, E (polar) = grises/blancos
COLORES_CLIMA = {
    "B (i) C'":      "#D49B27",  # árido frío
    "B (o , i) C'":  "#B07000",  # árido semi-frío
    "B (r) D'":      "#8B5A00",  # árido templado
    "C (i) C'":      "#7FB069",  # templado frío
    "D (i) B'":      "#8B6BB1",  # frío árido
    "D (i) C'":      "#5B7DB1",  # frío templado
    "E (d) B'":      "#B8B8B8",  # polar árido
    "Glaciar":        "#FFFFFF",  # glaciar
    "Loma":           "#A8D5A8",  # loma
}

# Orden de categorias para la leyenda (jerarquizado)
ORDEN_CLIMA = [
    "B (i) C'",
    "B (o , i) C'",
    "B (r) D'",
    "C (i) C'",
    "D (i) B'",
    "D (i) C'",
    "E (d) B'",
    "Glaciar",
    "Loma",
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

# 3) Clima
capa_clima = QgsVectorLayer(f"{GDB}|layername=clasif_clima_19_PairwiseClip", "Clima", "ogr")
cats = []
for codigo in ORDEN_CLIMA:
    if codigo in COLORES_CLIMA:
        s = QgsFillSymbol.createSimple({"color": COLORES_CLIMA[codigo], "outline_color": "#555555", "outline_width": "0.3"})
        cats.append(QgsRendererCategory(codigo, s, codigo))
capa_clima.setRenderer(QgsCategorizedSymbolRenderer("CODIGO", cats))
capa_clima.setOpacity(0.85)
proyecto.addMapLayer(capa_clima)

# Layout
half_size = 60000
extent = QgsRectangle(CX - half_size, CY - half_size, CX + half_size, CY + half_size)
print(f"Extent 120km x 120km, escala 1:{ESCALA}, CX={CX}, CY={CY}", flush=True)

manager = proyecto.layoutManager()
prev = manager.layoutByName("Layout_Climatico")
if prev: manager.removeLayout(prev)
layout = QgsPrintLayout(proyecto)
layout.setName("Layout_Climatico")
manager.addLayout(layout)
pc = layout.pageCollection()
pg = QgsLayoutItemPage(layout)
pg.setPageSize(QgsLayoutSize(PAGE_SIZE, PAGE_SIZE, QgsUnitTypes.LayoutMillimeters))
if pc.pageCount() > 0: pc.page(0).setPageSize(pg.pageSize())
else: pc.addPage(pg)

# Título principal
lbl = QgsLayoutItemLabel(layout)
lbl.setText("MAPA CLIM\u00c1TICO - CUENCA DE HUARAL")
f = QFont("Times New Roman", 20); f.setBold(True); lbl.setFont(f)
lbl.setFontColor(QColor(0,0,0)); lbl.adjustSizeToText()
lbl.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 105, 6, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(lbl)

# Subtítulo: datum + fuente
sub = QgsLayoutItemLabel(layout)
sub.setText("Mapa N.\u00b0 1  |  WGS84 / UTM Zona 18S  |  Sistema K\u00f6ppen-Geiger adaptado al Per\u00fa")
f = QFont("Times New Roman", 9); f.setItalic(True); sub.setFont(f)
sub.setFontColor(QColor(60,60,60)); sub.adjustSizeToText()
sub.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 105, 18, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(sub)

# Marco decorativo
frame = QgsLayoutItemShape(layout)
frame.setShapeType(QgsLayoutItemShape.Rectangle)
frame.attemptMove(QgsLayoutPoint(MAP_LEFT-2, MAP_TOP-2, QgsUnitTypes.LayoutMillimeters))
frame.attemptResize(QgsLayoutSize(MAP_SIZE+4, MAP_SIZE+4, QgsUnitTypes.LayoutMillimeters))
frame.setPen(QPen(QColor(0,0,0), 2.0)); frame.setBrush(QBrush(QColor(245,245,235)))
layout.addLayoutItem(frame)

# Mapa
mapa = QgsLayoutItemMap(layout)
mapa.attemptResize(QgsLayoutSize(MAP_SIZE, MAP_SIZE, QgsUnitTypes.LayoutMillimeters))
mapa.attemptMove(QgsLayoutPoint(MAP_LEFT, MAP_TOP, QgsUnitTypes.LayoutMillimeters))
mapa.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(EPSG_UTM))
layout.addLayoutItem(mapa)
mapa.setExtent(extent)
mapa.setBackgroundColor(QColor(245, 245, 235))

# Grilla
grid = QgsLayoutItemMapGrid("Grilla", mapa)
grid.setEnabled(True); grid.setStyle(QgsLayoutItemMapGrid.Cross)
grid.setIntervalX(GRID_INTERVAL); grid.setIntervalY(GRID_INTERVAL)
grid.setGridLineColor(QColor(100,100,100)); grid.setGridLineWidth(0.15)
grid.setCrossLength(2.0); grid.setAnnotationEnabled(True)
grid.setAnnotationPrecision(0)
fnt = QFont("Arial", 11); fnt.setBold(True); grid.setAnnotationFont(fnt)
grid.setAnnotationFontColor(QColor(0, 0, 0))
grid.setAnnotationFormat(QgsLayoutItemMapGrid.Decimal)
mapa.grids().addGrid(grid)

# Leyenda
leyenda = QgsLayoutItemLegend(layout); leyenda.setTitle("Clasificaci\u00f3n Clim\u00e1tica")
leyenda.updateLegend()
leyenda.attemptResize(QgsLayoutSize(60, 60, QgsUnitTypes.LayoutMillimeters))
leyenda.attemptMove(QgsLayoutPoint(MAP_LEFT + MAP_SIZE - 65, MAP_TOP + 3, QgsUnitTypes.LayoutMillimeters))
leyenda.setBackgroundEnabled(True); leyenda.setBackgroundColor(QColor(255,255,255,220))
leyenda.setFrameEnabled(True); leyenda.setFrameStrokeColor(QColor(0,0,0))
layout.addLayoutItem(leyenda)

# Escala grafica
bar = QgsLayoutItemScaleBar(layout)
bar.setStyle("Single Box"); bar.setLinkedMap(mapa)
bar.setUnits(QgsUnitTypes.DistanceKilometers); bar.setUnitLabel("km")
bar.setNumberOfSegments(3); bar.setNumberOfSubdivisions(2)
bar.setFont(QFont("Arial", 9)); bar.setHeight(3.5)
bar.setUnitsPerSegment(20)
bar.attemptMove(QgsLayoutPoint(MAP_LEFT + 5, MAP_TOP + MAP_SIZE - 15, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(bar)

# Norte
flecha = QgsLayoutItemPicture(layout)
flecha.setPicturePath(r"C:\OSGeo4W\apps\qgis\svg\arrows\NorthArrow_01.svg")
flecha.setLinkedMap(mapa)
flecha.attemptResize(QgsLayoutSize(20, 20, QgsUnitTypes.LayoutMillimeters))
flecha.attemptMove(QgsLayoutPoint(MAP_LEFT + 5, MAP_TOP + 3, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(flecha)

# Etiquetas ciudades
for nombre_d, x, y in [("HUARAL", 266000, 8745000), ("CHANCAY", 250000, 8730000), ("AUCALLAMA", 275000, 8725000)]:
    lbl = QgsLayoutItemLabel(layout); lbl.setText(nombre_d)
    fd = QFont("Arial", 12); fd.setBold(True); lbl.setFont(fd)
    lbl.setFontColor(QColor(0,0,0)); lbl.adjustSizeToText()
    px = MAP_LEFT + (x - extent.xMinimum()) / (extent.xMaximum() - extent.xMinimum()) * MAP_SIZE - 15
    py = MAP_TOP + (extent.yMaximum() - y) / (extent.yMaximum() - extent.yMinimum()) * MAP_SIZE - 3
    lbl.attemptMove(QgsLayoutPoint(px, py, QgsUnitTypes.LayoutMillimeters))
    layout.addLayoutItem(lbl)

# Pie: nota de fuente
pie = QgsLayoutItemLabel(layout)
pie.setText("Fuente: Elaboraci\u00f3n propia a partir de capa de Clasificaci\u00f3n Clim\u00e1tica (pairwise clip). Proyecci\u00f3n: WGS84 / UTM Zona 18S.")
f = QFont("Arial", 7); f.setItalic(True); pie.setFont(f)
pie.setFontColor(QColor(80,80,80)); pie.adjustSizeToText()
pie.attemptMove(QgsLayoutPoint(25, PAGE_SIZE - 4, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(pie)

layout.refresh()
qgz_path = os.path.join(OUTPUT, "mapa_climatico.qgz")
proyecto.write(qgz_path)
print(f"=== Saved to {qgz_path} ===", flush=True)


