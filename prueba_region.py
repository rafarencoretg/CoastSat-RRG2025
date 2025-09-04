import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
import matplotlib.dates as mdates
import os
from matplotlib.colors import LinearSegmentedColormap

# === RUTA DE DATOS ===
ruta_archivo = r"C:\Users\Rafael\Desktop\CoastSat-RRG-master2\data\archivo_centrado_chi0301_a_chi0345.csv"
df = pd.read_csv(ruta_archivo)
df['dates'] = pd.to_datetime(df['dates'])
df = df.set_index('dates')

# === MATRIZ: transectos como filas, fechas como columnas ===
df_transectos = df.T  # Cada fila es un transecto (ej: chi0318-0003)
transectos = df_transectos.index
fechas = df_transectos.columns

# === CONFIGURACIÓN GENERAL ===
data = df_transectos.values
vmin, vmax = -100, 100
norm = TwoSlopeNorm(vcenter=0, vmin=vmin, vmax=vmax)

# === VERSIÓN 1: EJE X EQUIDISTANTE (por año) ===
fig1, ax1 = plt.subplots(figsize=(14, 10))

x1 = np.arange(len(fechas) + 1)
y1 = np.arange(len(transectos) + 1)

# Crear el colormap para los valores actuales
colors = [(0, 'red'), (0.5, 'white'), (1, 'blue')]  # Define la transición de colores
cmap = LinearSegmentedColormap.from_list('custom_cmap', colors, N=256)

c1 = ax1.pcolormesh(x1, y1, data, cmap=cmap, norm=norm, shading='auto')

# Etiquetas X como años, equidistantes
years = [f.year for f in fechas]
ax1.set_xticks(np.arange(len(fechas)))
ax1.set_xticklabels(years, rotation=90, fontsize=7)

# Etiquetas Y: transectos ocultos o reducidos para no colapsar
ax1.set_yticks(np.arange(0.5, len(transectos), 5))
ax1.set_yticklabels(transectos[::5], fontsize=6)

ax1.set_title("Heatmap (espaciado equidistante por año)")
ax1.set_xlabel("Año (espaciado uniforme)")
ax1.set_ylabel("Transectos")
fig1.colorbar(c1, ax=ax1, label="Distancia relativa centrada")
fig1.tight_layout()
plt.savefig(r"C:\Users\Rafael\Desktop\CoastSat-RRG-master2\data\heatmap_transectos_equidistante.png", dpi=300)

# === VERSIÓN 2: EJE X TEMPORAL REAL ===
fig2, ax2 = plt.subplots(figsize=(14, 10))

# Reconvertir fechas como valores datetime para que el eje X sea real
# Eje X: fechas extendidas +1

# Invertir orden de transectos y data para que códigos más altos (norte) estén más abajo




x2 = mdates.date2num(fechas)
x2_extended = np.append(x2, x2[-1] + (x2[-1] - x2[-2]))
y2_extended = np.arange(len(transectos) + 1)

X2, Y2 = np.meshgrid(x2_extended, y2_extended)


colors = [(0, 'red'), (0.5, 'white'), (1, 'blue')]  # Define la transición de colores
cmap = LinearSegmentedColormap.from_list('custom_cmap', colors, N=256)

c2 = ax2.pcolormesh(X2, Y2, data, cmap=cmap, norm=norm, shading='auto')

transectos = transectos[::-1]
data = data[::-1, :]  # Invertir filas (eje Y)

# Formato eje de fechas
ax2.xaxis_date()
ax2.xaxis.set_major_locator(mdates.YearLocator())
ax2.xaxis.set_major_formatter(mdates.DateFormatter('%Y'))
plt.setp(ax2.get_xticklabels(), rotation=90, fontsize=7)

# Etiquetas Y reducidas
# === Agrupar transectos (invertidos) por código de playa ===
playas = {}
for idx, transecto in enumerate(transectos):
    codigo_playa = transecto.split('-')[0]
    if codigo_playa not in playas:
        playas[codigo_playa] = []
    playas[codigo_playa].append(idx)

# Calcular centro vertical de cada grupo para poner etiquetas
y_labels_pos = []
y_labels_text = []
for playa, indices in playas.items():
    centro = np.mean(indices)
    y_labels_pos.append(centro + 0.5)
    y_labels_text.append(playa)

# Aplicar etiquetas
ax2.set_yticks(y_labels_pos)
ax2.set_yticklabels(y_labels_text, fontsize=7)

for _, indices in playas.items():
    if indices:
        y_line = min(indices)  # Separador antes del siguiente grupo (recuerda que está invertido)
        ax2.axhline(y=y_line, color='gray', linewidth=0.3, linestyle='--')


ax2.set_title("Heatmap (espaciado real según fecha)")
ax2.set_xlabel("Fecha real")
ax2.set_ylabel("Transectos")
fig2.colorbar(c2, ax=ax2, label="Distancia relativa centrada")
fig2.tight_layout()

plt.show()
plt.savefig(r"C:\Users\Rafael\Desktop\CoastSat-RRG-master2\data\heatmap_transectos_real.png", dpi=300)

print("✅ Heatmaps generados correctamente.")
