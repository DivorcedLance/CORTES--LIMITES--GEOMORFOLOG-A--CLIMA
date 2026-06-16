import os, sys
from qgis.core import (
    QgsProject, QgsLayoutExporter,
)
from qgis.PyQt.QtWidgets import QApplication

app = QApplication.instance()
if app is None:
    app = QApplication(sys.argv)

# Argumento: nombre del qgz (sin extension) y nombre del layout
# Ej: export_qgz.py mapa_climatico.qgz Layout_Climatico
qgz_name = sys.argv[1] if len(sys.argv) > 1 else "mapa_climatico.qgz"
layout_name = sys.argv[2] if len(sys.argv) > 2 else "Layout_Climatico"

base = r"C:\Users\divor\Downloads\CORTES, LIMITES, GEOMORFOLOGÍA, CLIMA\output"
# Detectar subcarpeta segun el nombre del mapa (mapa_X.qgz -> X/)
map_name = qgz_name.replace("mapa_", "").replace(".qgz", "")
# Caso especial: geologico -> hidrogeologico (mantener consistencia con el README)
if map_name == "geologico":
    map_name = "hidrogeologico"
subfolder = os.path.join(base, map_name)
project_path = os.path.join(subfolder, qgz_name)
output_path = os.path.join(subfolder, f"Layout_{map_name}.png")

# Remove existing PNG so we can overwrite
if os.path.exists(output_path):
    try: os.remove(output_path)
    except: pass

proyecto = QgsProject.instance()
proyecto.read(project_path)
print(f"Project loaded: {proyecto.fileName()}", flush=True)

layout = proyecto.layoutManager().layoutByName(layout_name)
print(f"Layout: {layout}", flush=True)

if layout:
    settings = QgsLayoutExporter.ImageExportSettings()
    settings.dpi = 300
    print(f"Exporting to {output_path}", flush=True)
    r = QgsLayoutExporter(layout).exportToImage(output_path, settings)
    print(f"Export result: {r}", flush=True)
print("DONE", flush=True)
