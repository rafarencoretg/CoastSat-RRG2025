import os
import glob
import geopandas as gpd
import rasterio
from rasterio.plot import show as rioshow
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.animation import FuncAnimation
import pandas as pd

def animar_puntos(sitename, fecha_inicio="2015-01-01"):
    # Rutas
    base_path = os.path.join("data", sitename)
    archivo_geojson = os.path.join(base_path, f"{sitename}_output_points.geojson") 
    carpeta_imagenes = os.path.join(base_path, "S2", "ms")

    # Cargar puntos
    gdf = gpd.read_file(archivo_geojson)
    print(f"Se cargaron {len(gdf)} observaciones totales.")

    # Excluir Landsat 7
    if 'satname' in gdf.columns:
        gdf = gdf[gdf["satname"] != "L7"].reset_index(drop=True)
        print(f"🔍 Se excluyeron observaciones del satélite L7. Quedan {len(gdf)} observaciones.")

    if 'date' not in gdf.columns:
        print("No se encontró la columna 'date'.")
        return

    # Convertir la columna 'date' a formato datetime
    gdf['date'] = pd.to_datetime(gdf['date'], errors='coerce')
    
    # Filtrar los datos a partir de la fecha especificada
    gdf = gdf[gdf['date'] >= fecha_inicio].reset_index(drop=True)
    print(f"Se filtran observaciones desde {fecha_inicio}. Quedan {len(gdf)} observaciones.")

    # Buscar la imagen más reciente
    imagenes = glob.glob(os.path.join(carpeta_imagenes, "*.tif"))
    if not imagenes:
        print("No se encontraron imágenes en la carpeta ms.")
        return

    imagen_mas_reciente = max(imagenes, key=os.path.getmtime)
    print(f"Usando imagen de fondo: {os.path.basename(imagen_mas_reciente)}")

    # Configurar figura
    fig, ax = plt.subplots(figsize=(10, 10))
    ax.set_aspect('equal')

    # Mostrar imagen con rasterio
    with rasterio.open(imagen_mas_reciente) as src:
        crs_imagen = src.crs
        gdf = gdf.to_crs(crs_imagen)
        rgb = src.read([3, 2, 1]).astype('float32')  # Leer bandas RGB
        rgb = rgb / rgb.max()  # Normalizar a rango [0-1]
        rioshow(rgb, transform=src.transform, ax=ax)

    # Ajustar límites del gráfico al GeoDataFrame
    minx, miny, maxx, maxy = gdf.total_bounds
    ax.set_xlim(minx, maxx)
    ax.set_ylim(miny, maxy)

    # Elementos gráficos para animar
    scatter_plot = ax.scatter([], [], color='red', s=10)
    date_text = ax.text(0.02, 0.95, '', transform=ax.transAxes, fontsize=12,
                        bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.7))
    satellite_text = ax.text(0.02, 0.90, '', transform=ax.transAxes, fontsize=12,
                             bbox=dict(boxstyle="round,pad=0.3", facecolor='white', alpha=0.7))

    def init():
        scatter_plot.set_offsets(np.empty((0, 2)))
        date_text.set_text('')
        satellite_text.set_text('')
        return scatter_plot, date_text, satellite_text

    def update(frame):
        geom = gdf.geometry.iloc[frame]
        date = str(gdf["date"].iloc[frame])
        satellite = str(gdf["satname"].iloc[frame])  # Obtener el satélite de la observación

        if geom.geom_type == "MultiPoint":
            coords = [(p.x, p.y) for p in geom.geoms]
            scatter_plot.set_offsets(coords)
        else:
            scatter_plot.set_offsets(np.empty((0, 2)))

        date_text.set_text(f"Fecha: {date[:10]}")
        satellite_text.set_text(f"Satélite: {satellite}")
        return scatter_plot, date_text, satellite_text

    anim = FuncAnimation(fig, update, frames=len(gdf), init_func=init,
                         blit=True, interval=200)

    return anim


sitename = "PLAYA_LAS_SALINAS_DE_PULLALLY"

# Definir la fecha de inicio (por ejemplo, desde 2015)
anim = animar_puntos(sitename, fecha_inicio="2023-05-01")

# Mostrar animación
plt.show()
