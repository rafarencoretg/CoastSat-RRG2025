import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm
from matplotlib.gridspec import GridSpec


def erosion_accretion_xt(filepath, transectos, diferencias, region, ruta, lista_playas):
    # Crear una figura con GridSpec para ajustar los tamaños
    fig = plt.figure(figsize=[25, 12])
    gs = GridSpec(2, 2, height_ratios=[0.25, 3], width_ratios=[2.5, 0.2])

    # Crear el eje para el gráfico de barras
    ax_bar = fig.add_subplot(gs[0, 0])
    # Crear el eje para el gráfico de pcolormesh
    ax_pcolormesh = fig.add_subplot(gs[1, :])

    # Obtener los años para las etiquetas del eje x
    years = diferencias.index.year
    count_per_year = calcular_valores_unicos_por_anio(filepath, transectos)
    unique_years = np.unique(years)
    unique_years_indices = [np.where(years == year)[0][0] for year in unique_years]

    # Crear el gráfico de barras
    ax_bar.bar(count_per_year.index, count_per_year.values, color='skyblue')
    ax_bar.set_ylabel('Images')
    ax_bar.set_xlim([years.min(), years.max() + 1])
    ax_bar.set_xticks(unique_years)
    ax_bar.set_xticklabels(unique_years, rotation=90)

    # Ajustar el normalizador si los valores no están balanceados
    if diferencias.values.min() >= 0 or diferencias.values.max() <= 0:
        print(f"Advertencia: Valores desbalanceados (solo positivos o negativos) en {region}")
        norm = Normalize(vmin=-90, vmax=90)
    else:
        norm = TwoSlopeNorm(vmin=-100, vcenter=0, vmax=100)

    # Crear el colormap para los valores actuales
    colors = [(0, 'red'), (0.5, 'white'), (1, 'blue')]  # Define la transición de colores
    cmap = LinearSegmentedColormap.from_list('custom_cmap', colors, N=256)

    # Crear el gráfico de color usando pcolormesh
    c = ax_pcolormesh.pcolormesh(diferencias.T, cmap=cmap, norm=norm, shading='auto')
   
    # Añadir una barra de color para mostrar la escala de valores
    colorbar = fig.colorbar(c, ax=ax_pcolormesh, pad=0.01)
    colorbar.set_label('Distance from average position [m]', rotation=90, labelpad=5)

    # Configurar las etiquetas de los ejes
    ax_pcolormesh.set_xlabel('Time')
    ax_pcolormesh.set_ylabel('Transects')
    ax_pcolormesh.set_title(f'Erosion/Accretion {region}')

    # Ajustar los índices de los años múltiplos de 2
    years_multiple_of_2 = [year for year in unique_years if year % 2 == 0]

    # Si el último año no está en la lista de múltiplos de 2, agrégalo manualmente
    last_year = unique_years[-1]
    if last_year not in years_multiple_of_2:
        years_multiple_of_2.append(last_year)
        years_multiple_of_2.sort()  # Ordenar la lista

    # Ajustar los índices de los años múltiplos de 2
    year_indices = np.linspace(0, len(diferencias), len(unique_years), endpoint=False, dtype=int)
    years_indices_multiple_of_2 = [unique_years_indices[unique_years.tolist().index(year)] for year in years_multiple_of_2]

    # Configurar las etiquetas de los ticks del eje x (cada 2 años), rotadas en 90 grados
    ax_pcolormesh.set_xticks(years_indices_multiple_of_2)
    ax_pcolormesh.set_xticklabels(years_multiple_of_2, rotation=90)

    # Configurar el eje y para mostrar solo el código de la playa en la mitad de la sección
    transecto_inicio = 0
    pos_y = []  # Lista para almacenar las posiciones del eje y para cada playa
    etiquetas_y = []  # Lista para almacenar los códigos de las playas

    # Dividir las transectos por playa
    for playa, (codigo_playa, transectos_por_playa) in lista_playas.items():
        # Obtener el punto medio de la sección de transectos de esta playa
        num_transectos = len(transectos_por_playa)
        mid_point = transecto_inicio + num_transectos // 2  # Punto medio para colocar el código de playa
        pos_y.append(mid_point)
        etiquetas_y.append(playa)
        transecto_inicio += num_transectos  # Actualizar el inicio del siguiente grupo de transectos

    ax_pcolormesh.set_yticks(pos_y)
    ax_pcolormesh.set_yticklabels(etiquetas_y)

    # Mostrar el gráfico
    plt.show()

    # Guardar la figura
    fig.savefig(ruta + f'/Erosion_Accretion_xt_{region}.png')


def calcular_valores_unicos_por_anio(file_path, transectos, fecha_columna='dates'):
    """
    Calcula la cantidad de valores únicos por año en las columnas numéricas de un archivo CSV.

    Args:
        file_path (str): Ruta del archivo CSV que contiene los datos.
        fecha_columna (str): Nombre de la columna de fechas en el archivo.

    Returns:
        dict: Diccionario con los años como claves y la cantidad de valores únicos como valores.
    """
    # Leer el archivo CSV
    df = pd.read_csv(file_path)

    # Asegurarse de que la columna de fechas esté en formato datetime
    if fecha_columna not in df.columns:
        raise ValueError(f"La columna '{fecha_columna}' no está en el archivo.")
    
    df[fecha_columna] = pd.to_datetime(df[fecha_columna], errors='coerce')
    
    if df[fecha_columna].isna().any():
        raise ValueError(f"La columna '{fecha_columna}' contiene valores de fecha no válidos.")
    
    # Extraer el año de las fechas
    df['year'] = df[fecha_columna].dt.year

    # Filtrar solo las columnas numéricas
    numeric_columns = df.select_dtypes(include=['number']).columns

    # Contar valores únicos por año en las columnas numéricas
    valores_unicos_por_anio = (df.groupby('year')[numeric_columns].nunique().sum(axis=1)-1)//len(transectos)
    return valores_unicos_por_anio




