import os, sys, tempfile
print("=== START HIDROLOGICO ===", flush=True)
from qgis.core import (
    QgsProject, QgsPrintLayout, QgsLayoutItemMap, QgsLayoutItemMapGrid,
    QgsLayoutItemPage, QgsLayoutSize, QgsLayoutPoint, QgsUnitTypes,
    QgsCoordinateReferenceSystem, QgsRectangle, QgsVectorLayer,
    QgsLayoutItemLegend, QgsLayoutItemScaleBar, QgsLayoutItemLabel,
    QgsLayoutItemPicture, QgsFillSymbol, QgsSingleSymbolRenderer,
    QgsLineSymbol, QgsSimpleLineSymbolLayer,
    QgsLayoutItemShape, QgsInvertedPolygonRenderer,
    QgsGeometry, QgsFeature, QgsVectorFileWriter,
)
from qgis.PyQt.QtWidgets import QApplication
from qgis.PyQt.QtGui import QFont, QColor, QPen, QBrush

app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)

GDB = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\input\gdb_geomapa\Geomorfología_MAPA.gdb"
RIOS_INDECI = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\input\shp_rios_indeci\Rios_y_Quebradas_INDECI_geogpsperu_SuyoPomalia.shp"
OUTPUT = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\output\hidrologico"
EPSG_UTM = 32718; PAGE_SIZE = 420; MAP_SIZE = 360; MAP_TOP = 50; MAP_LEFT = 25
GRID_INTERVAL = 10000.0; CX = 290000; CY = 8750765; ESCALA = 324000

proyecto = QgsProject.instance()
proyecto.clear()
proyecto.setCrs(QgsCoordinateReferenceSystem.fromEpsgId(EPSG_UTM))

# Extent
half_size = 60000
extent = QgsRectangle(CX - half_size, CY - half_size, CX + half_size, CY + half_size)

# Calcular límite de la cuenca desde la unión de polígonos climáticos
capa_clima_ref = QgsVectorLayer(f"{GDB}|layername=clasif_clima_19_PairwiseClip", "ClimaRef", "ogr")
cuenca_geom = None
for feat in capa_clima_ref.getFeatures():
    g = feat.geometry()
    if cuenca_geom is None:
        cuenca_geom = g
    else:
        cuenca_geom = cuenca_geom.combine(g)
cuenca_hull = cuenca_geom.convexHull()
hull_wkt = cuenca_hull.asWkt()
print(f"Hull WKT length: {len(hull_wkt)}", flush=True)

# LÍMITE DE CUENCA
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

# RÍOS INDECI - filtrar por convex hull
cuenca_ext = cuenca_hull.boundingBox()
buf = 500
bbox_wkt = f"POLYGON(({cuenca_ext.xMinimum()-buf} {cuenca_ext.yMinimum()-buf}, {cuenca_ext.xMaximum()+buf} {cuenca_ext.yMinimum()-buf}, {cuenca_ext.xMaximum()+buf} {cuenca_ext.yMaximum()+buf}, {cuenca_ext.xMinimum()-buf} {cuenca_ext.yMaximum()+buf}, {cuenca_ext.xMinimum()-buf} {cuenca_ext.yMinimum()-buf}))"
capa_rios = QgsVectorLayer(RIOS_INDECI, "R\u00edos y quebradas", "ogr")
capa_rios.setSubsetString(f"intersects($geometry, geom_from_wkt('{bbox_wkt}'))")
# Color estándar ANA/HIDRICOS: azul cobalto
sym = QgsLineSymbol(); sym.deleteSymbolLayer(0)
sl = QgsSimpleLineSymbolLayer(); sl.setColor(QColor("#0D47A1")); sl.setWidth(0.7)
sym.appendSymbolLayer(sl)
capa_rios.setRenderer(QgsSingleSymbolRenderer(sym))
proyecto.addMapLayer(capa_rios)  # sobre provincias

# MASCARA encima de los datos
proyecto.addMapLayer(masc_layer, False)

# LIMITE encima de todo
proyecto.addMapLayer(lim_layer)

# Layout
manager = proyecto.layoutManager()
prev = manager.layoutByName("Layout_Hidrologico")
if prev: manager.removeLayout(prev)
layout = QgsPrintLayout(proyecto)
layout.setName("Layout_Hidrologico")
manager.addLayout(layout)
pc = layout.pageCollection()
pg = QgsLayoutItemPage(layout)
pg.setPageSize(QgsLayoutSize(PAGE_SIZE, PAGE_SIZE, QgsUnitTypes.LayoutMillimeters))
if pc.pageCount() > 0: pc.page(0).setPageSize(pg.pageSize())
else: pc.addPage(pg)

# Título
lbl = QgsLayoutItemLabel(layout)
lbl.setText("MAPA HIDROL\u00d3GICO - CUENCA DE HUARAL")
f = QFont("Times New Roman", 20); f.setBold(True); lbl.setFont(f)
lbl.setFontColor(QColor(0,0,0)); lbl.adjustSizeToText()
lbl.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 110, 6, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(lbl)

# Subtítulo
sub = QgsLayoutItemLabel(layout)
sub.setText("Mapa N.\u00b0 3  |  WGS84 / UTM Zona 18S  |  Red Hidrogr\u00e1fica (INDECI)")
f = QFont("Times New Roman", 9); f.setItalic(True); sub.setFont(f)
sub.setFontColor(QColor(60,60,60)); sub.adjustSizeToText()
sub.attemptMove(QgsLayoutPoint(PAGE_SIZE/2 - 110, 18, QgsUnitTypes.LayoutMillimeters))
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

leyenda = QgsLayoutItemLegend(layout); leyenda.setTitle("Red Hidrogr\u00e1fica")
leyenda.updateLegend()
leyenda.attemptResize(QgsLayoutSize(60, 40, QgsUnitTypes.LayoutMillimeters))
leyenda.attemptMove(QgsLayoutPoint(MAP_LEFT + 8, MAP_TOP + MAP_SIZE - 48, QgsUnitTypes.LayoutMillimeters))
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
pie.setText("Fuente: INDECI - Inventario Nacional de R\u00edos y Quebradas del Per\u00fa. Proyecci\u00f3n: WGS84 / UTM Zona 18S.")
f = QFont("Arial", 7); f.setItalic(True); pie.setFont(f)
pie.setFontColor(QColor(80,80,80)); pie.adjustSizeToText()
pie.attemptMove(QgsLayoutPoint(25, PAGE_SIZE - 4, QgsUnitTypes.LayoutMillimeters))
layout.addLayoutItem(pie)

layout.refresh()
qgz_path = os.path.join(OUTPUT, "mapa_hidrologico.qgz")
proyecto.write(qgz_path)
print(f"=== Saved to {qgz_path} ===", flush=True)


