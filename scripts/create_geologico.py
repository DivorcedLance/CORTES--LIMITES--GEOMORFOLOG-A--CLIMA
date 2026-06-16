import os, sys, tempfile
print("=== START HIDROGEOLOGICO ===", flush=True)
from qgis.core import (
    QgsProject, QgsPrintLayout, QgsLayoutItemMap, QgsLayoutItemMapGrid,
    QgsLayoutItemPage, QgsLayoutSize, QgsLayoutPoint, QgsUnitTypes,
    QgsCoordinateReferenceSystem, QgsRectangle, QgsVectorLayer,
    QgsLayoutItemLegend, QgsLayoutItemScaleBar, QgsLayoutItemLabel,
    QgsLayoutItemPicture, QgsFillSymbol, QgsSingleSymbolRenderer,
    QgsCategorizedSymbolRenderer, QgsRendererCategory,
    QgsLayoutItemShape, QgsInvertedPolygonRenderer,
    QgsGeometry, QgsFeature, QgsVectorFileWriter,
)
from qgis.PyQt.QtWidgets import QApplication
from qgis.PyQt.QtGui import QFont, QColor, QPen, QBrush

app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)

GDB = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\input\gdb_geomapa\Geomorfología_MAPA.gdb"
HIDRO = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\input\shp_hidrogeologia\Hidrogeologia_Nacional_geogpsperu_SuyoPomalia_931381206.shp"
OUTPUT = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\output\hidrogeologico"
EPSG_UTM = 32718; PAGE_SIZE = 420; MAP_SIZE = 360; MAP_TOP = 50; MAP_LEFT = 25
GRID_INTERVAL = 10000.0; CX = 290000; CY = 8750765; ESCALA = 324000

proyecto = QgsProject.instance()
proyecto.clear()
proyecto.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(EPSG_UTM))

half_size = 60000
extent = QgsRectangle(CX - half_size, CY - half_size, CX + half_size, CY + half_size)

# Calcular límite de la cuenca
capa_clima_ref = QgsVectorLayer(f"{GDB}|layername=clasif_clima_19_PairwiseClip", "ClimaRef", "ogr")
cuenca_geom = None
for feat in capa_clima_ref.getFeatures():
    g = feat.geometry()
    if cuenca_geom is None:
        cuenca_geom = g
    else:
        cuenca_geom = cuenca_geom.combine(g)
cuenca_hull = cuenca_geom.convexHull()
print(f"Hull WKT length: {len(cuenca_hull.asWkt())}", flush=True)

# LÍMITE
pid = os.getpid()
tmp_lim = os.path.join(tempfile.gettempdir(), f"cuenca_lim_{pid}.gpkg")
if os.path.exists(tmp_lim): os.remove(tmp_lim)
lim_mem = QgsVectorLayer("MultiPolygon?crs=EPSG:32718", "tmp_l", "memory")
prov = lim_mem.dataProvider()
f = QgsFeature(); f.setGeometry(cuenca_geom); prov.addFeature(f)
lim_mem.updateExtents()
QgsVectorFileWriter.writeAsVectorFormat(lim_mem, tmp_lim, "UTF-8", lim_mem.crs(), "GPKG")
lim_layer = QgsVectorLayer(tmp_lim, "L\u00edmite de Cuenca", "ogr")
sym_lim = QgsFillSymbol.createSimple({"color": "0,0,0,0", "outline_color": "#000000", "outline_width": "2.5"})
lim_layer.setRenderer(QgsSingleSymbolRenderer(sym_lim))
proyecto.addMapLayer(lim_layer)  # SÍ en leyenda

# MÁSCARA
tmp_masc = os.path.join(tempfile.gettempdir(), f"cuenca_masc_{pid}.gpkg")
if os.path.exists(tmp_masc): os.remove(tmp_masc)
map_poly = QgsGeometry.fromRect(extent)
masc_geom = map_poly.difference(cuenca_hull)
masc_mem = QgsVectorLayer("MultiPolygon?crs=EPSG:32718", "tmp_m", "memory")
prov = masc_mem.dataProvider()
f = QgsFeature(); f.setGeometry(masc_geom); prov.addFeature(f)
masc_mem.updateExtents()
QgsVectorFileWriter.writeAsVectorFormat(masc_mem, tmp_masc, "UTF-8", masc_mem.crs(), "GPKG")
masc_layer = QgsVectorLayer(tmp_masc, "Mascara", "ogr")
sym_masc = QgsFillSymbol.createSimple({"color": "245,245,235,255", "outline_color": "#000000", "outline_width": "0"})
masc_layer.setRenderer(QgsSingleSymbolRenderer(sym_masc))

# HIDROGEOLOGÍA - paleta estándar hidrogeológica
# Acuíferos porosos: azul claro→oscuro
# Acuíferos fisurados: teal
# Acuitardos: rosa/magenta
# Acuifugos: gris oscuro
# Otros: cyan/agua
COLORES_HIDRO = {
    # ACUÍFEROS POROSOS
    "Acu\u00edfero Poroso No Consolidado Alta":   "#1565C0",
    "Acu\u00edfero Poroso No Consolidado Media":  "#64B5F6",
    # ACUÍFEROS FISURADOS
    "Acu\u00edfero Fisurado Volc\u00e1nico":       "#26A69A",
    "Acu\u00edfero Fisurado Volc\u00e1nico Sedimentario": "#4DB6AC",
    "Acu\u00edfero Fisurado Sedimentario":         "#00897B",
    "Acu\u00edfero Fisurado Karstico":             "#7E57C2",
    # ACUITARDOS
    "Acuitardo Sedimentario":                     "#EC407A",
    "Acuitardo Volc\u00e1nico":                   "#F06292",
    "Acuitardo Volc\u00e1nico Sedimentario":     "#F48FB1",
    "Acuitardo Metam\u00f3rfico":                 "#AD1457",
    "Acuitardo Intrusivo":                        "#C2185B",
    # ACUIFUGOS
    "Acuifugo Metam\u00f3rfico":                  "#424242",
    # OTROS
    "Laguna":                                     "#4FC3F7",
}

# Orden jerarquizado: Acuíferos → Acuitardos → Acuifugos → Otros
ORDEN_HIDRO = [
    # ACUÍFEROS
    "Acu\u00edfero Poroso No Consolidado Alta",
    "Acu\u00edfero Poroso No Consolidado Media",
    "Acu\u00edfero Fisurado Volc\u00e1nico",
    "Acu\u00edfero Fisurado Volc\u00e1nico Sedimentario",
    "Acu\u00edfero Fisurado Sedimentario",
    "Acu\u00edfero Fisurado Karstico",
    # ACUITARDOS
    "Acuitardo Sedimentario",
    "Acuitardo Volc\u00e1nico",
    "Acuitardo Volc\u00e1nico Sedimentario",
    "Acuitardo Metam\u00f3rfico",
    "Acuitardo Intrusivo",
    # ACUIFUGOS
    "Acuifugo Metam\u00f3rfico",
    # OTROS
    "Laguna",
]

# Hidrogeología
cuenca_ext = cuenca_hull.boundingBox()
buf = 500
bbox_wkt = f"POLYGON(({cuenca_ext.xMinimum()-buf} {cuenca_ext.yMinimum()-buf}, {cuenca_ext.xMaximum()+buf} {cuenca_ext.yMinimum()-buf}, {cuenca_ext.xMaximum()+buf} {cuenca_ext.yMaximum()+buf}, {cuenca_ext.xMinimum()-buf} {cuenca_ext.yMaximum()+buf}, {cuenca_ext.xMinimum()-buf} {cuenca_ext.yMinimum()-buf}))"
capa_hidro = QgsVectorLayer(HIDRO, "Hidrogeolog\u00eda", "ogr")
capa_hidro.setSubsetString(f"intersects($geometry, geom_from_wkt('{bbox_wkt}'))")

cats = []
for v in ORDEN_HIDRO:
    if v in COLORES_HIDRO:
        s = QgsFillSymbol.createSimple({"color": COLORES_HIDRO[v], "outline_color": "#555555", "outline_width": "0.2"})
        cats.append(QgsRendererCategory(v, s, v))
capa_hidro.setRenderer(QgsCategorizedSymbolRenderer("CLAS_HICRO", cats))
capa_hidro.setOpacity(0.7)
proyecto.addMapLayer(capa_hidro)

# MÁSCARA encima de los datos
proyecto.addMapLayer(masc_layer, False)

# LÍMITE encima
proyecto.addMapLayer(lim_layer)

# Layout
manager = proyecto.layoutManager()
prev = manager.layoutByName("Layout_Geologico")
if prev: manager.removeLayout(prev)
layout = QgsPrintLayout(proyecto)
layout.setName("Layout_Hidrogeologico")
manager.addLayout(layout)
pc = layout.pageCollection()
pg = QgsLayoutItemPage(layout)
pg.setPageSize(QgsLayoutSize(PAGE_SIZE, PAGE_SIZE, QgsUnitTypes.LayoutMillimeters))
if pc.pageCount() > 0: pc.page(0).setPageSize(pg.pageSize())
else: pc.addPage(pg)

# Título
lbl = QgsLayoutItemLabel(layout)
lbl.setText("MAPA HIDROGEOL\u00d3GICO - CUENCA DE HUARAL")
f = QFont("Times New Roman", 20); f.setBold(True); lbl.setFont(f)
lbl.setFontColor(QColor(0,0,0)); lbl.adjustSizeToText()
lbl.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 120, 6, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(lbl)

# Subtítulo
sub = QgsLayoutItemLabel(layout)
sub.setText("Mapa N.\u00b0 4  |  WGS84 / UTM Zona 18S  |  Unidades Hidrogeol\u00f3gicas (CLAS_HICRO)")
f = QFont("Times New Roman", 9); f.setItalic(True); sub.setFont(f)
sub.setFontColor(QColor(60,60,60)); sub.adjustSizeToText()
sub.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 120, 18, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(sub)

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
grid.setAnnotationPrecision(0)
fnt = QFont("Arial", 11); fnt.setBold(True); grid.setAnnotationFont(fnt)
grid.setAnnotationFontColor(QColor(0, 0, 0))
grid.setAnnotationFormat(QgsLayoutItemMapGrid.Decimal)
mapa.grids().addGrid(grid)

# Leyenda con headers jerárquicos
leyenda = QgsLayoutItemLegend(layout); leyenda.setTitle("Unidades Hidrogeol\u00f3gicas")
leyenda.updateLegend()
leyenda.attemptResize(QgsLayoutSize(72, 70, QgsUnitTypes.LayoutMillimeters))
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
flecha.attemptMove(QgsLayoutPoint(MAP_LEFT + MAP_SIZE - 25, MAP_TOP + 3, QgsUnitTypes.LayoutMillimeters))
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
pie.setText("Fuente: Hidrogeolog\u00eda Nacional del Per\u00fa. Proyecci\u00f3n: WGS84 / UTM Zona 18S.")
f = QFont("Arial", 7); f.setItalic(True); pie.setFont(f)
pie.setFontColor(QColor(80,80,80)); pie.adjustSizeToText()
pie.attemptMove(QgsLayoutPoint(25, PAGE_SIZE - 4, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(pie)

layout.refresh()
qgz_path = os.path.join(OUTPUT, "mapa_hidrogeologico.qgz")
proyecto.write(qgz_path)
print(f"=== Saved to {qgz_path} ===", flush=True)


