# Pràctica QGIS · La mateixa dada, tres camins (WMS, SHP, GPKG)
# Cartografia i Geoinformació · UB · fragments de codi de la sessió
# Executa’ls a la consola de Python de QGIS (Ctrl+Alt+P) i canvia les rutes.
# No l’executis sencer: copia cada bloc quan toqui.


# ======================================================================
# 1. On viu el SRC d’un WMS
# ======================================================================
# Consola de Python (Ctrl+Alt+P)
lyr = iface.activeLayer()    # la capa WMS
print(lyr.crs().authid())    # EPSG:25831
print(lyr.source())          # ...crs=EPSG:25831&...url=...


# ======================================================================
# 2. Llegir l’SRC d’un GeoPackage amb Python
# ======================================================================
# Consola de QGIS o qualsevol Python
import sqlite3
con = sqlite3.connect(r'C:/practica_qgis/gpkg/divisions.gpkg')
sql = 'SELECT table_name, srs_id FROM gpkg_geometry_columns'
for fila in con.execute(sql):
    print(fila)       # ('municipis_5000', 25831) ...
sql = 'SELECT * FROM gpkg_spatial_ref_sys'
for fila in con.execute(sql):
    print(fila[:4])   # nom, srs_id, 'EPSG', codi


# ======================================================================
# 3. Llista l’SRC de totes les capes del projecte
# ======================================================================
# Consola de Python de QGIS (Ctrl+Alt+P)
for lyr in QgsProject.instance().mapLayers().values():
    print(lyr.name(), lyr.crs().authid())
print('Projecte:', QgsProject.instance().crs().authid())

# El text del .prj (canvia la ruta)
print(open(r'C:/practica_qgis/shp/municipis.prj').read())


# ======================================================================
# 4. Quatre llocs: capa
# ======================================================================
lyr = iface.activeLayer()
print(lyr.crs().authid())        # EPSG:25831
# Assignar (no toca els números):
lyr.setCrs(QgsCoordinateReferenceSystem('EPSG:25831'))


# ======================================================================
# 5. Quatre llocs: transformació
# ======================================================================
ct = QgsCoordinateTransform(
    QgsCoordinateReferenceSystem('EPSG:23031'),
    QgsCoordinateReferenceSystem('EPSG:25831'),
    QgsProject.instance())
print(ct.transform(QgsPointXY(430437.7, 4581991.9)))


# ======================================================================
# 6. Quatre llocs: projecte
# ======================================================================
proj = QgsProject.instance()
proj.setCrs(QgsCoordinateReferenceSystem('EPSG:25831'))
print(proj.crs().description(), proj.ellipsoid())


# ======================================================================
# 7. Quatre llocs: sortida
# ======================================================================
processing.run('native:reprojectlayer', {
    'INPUT': iface.activeLayer(),
    'TARGET_CRS': 'EPSG:4258',
    'OUTPUT': 'C:/practica_qgis/projecte/sortida.gpkg'})


# ======================================================================
# 8. Alçada el·lipsoidal → altitud amb una malla
# ======================================================================
import pyproj   # fora de QGIS: pip install pyproj
pyproj.network.set_network_enabled(True)  # baixa malles
t = pyproj.Transformer.from_crs(
    'EPSG:4937',          # ETRS89 3D: lon, lat, h
    'EPSG:25831+5782',    # UTM 31N + altitud Alacant
    always_xy=True)
print(t.transform(2.1669, 41.3846, 100.0))
# Sense la malla del geoide, PROJ avisa i torna H = h


# ======================================================================
# 9. Assignar i reprojectar amb Python
# ======================================================================
# ASSIGNAR: canvia l’etiqueta, no els números
lyr = iface.activeLayer()
lyr.setCrs(QgsCoordinateReferenceSystem('EPSG:25831'))

# REPROJECTAR: números nous en una capa nova
gpkg = 'C:/practica_qgis/projecte/la_meva_comarca.gpkg'
processing.run('native:reprojectlayer', {
    'INPUT': lyr, 'TARGET_CRS': 'EPSG:4258',
    'OUTPUT': f'ogr:dbname={gpkg} table=municipis_4258'})


# ======================================================================
# 10. Àrea plana o àrea sobre l’el·lipsoide
# ======================================================================
# $area: el·lipsoide · area(@geometry): pla
ctx = QgsProject.instance().transformContext()
da = QgsDistanceArea()
da.setSourceCrs(lyr.crs(), ctx)
da.setEllipsoid('GRS80')
for f in lyr.getFeatures():
    print(round(da.measureArea(f.geometry())/1e6, 2))
