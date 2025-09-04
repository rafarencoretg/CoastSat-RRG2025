import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap, Normalize, TwoSlopeNorm, BoundaryNorm
from matplotlib.gridspec import GridSpec


def procesar_y_unificar_archivos(base_path, country_info, region, ruta_resumen):
    """
    Procesa y unifica los archivos de diferentes playas, luego realiza las siguientes tareas:
    1. Elimina columnas "Unnamed".
    2. Copia valores de columnas *_0001 en las correspondientes *_0000.
    3. Guarda los resultados unificados en CSV y Excel.
    
    Parámetros:
    - base_path (str): Ruta base donde están las carpetas de playas.
    - country_info (dict): Información del país con las playas y sus datos.
    - region (str): La región de interés.
    - ruta_resumen (str): Ruta donde se guardarán los archivos unificados.
    
    Retorna:
    - DataFrame unificado procesado.
    """
    # Lista para almacenar los DataFrames de todas las playas
    dataframes = []

    # Iterar sobre las playas de la región
    for beach, beach_data in country_info["region"][region].items():
        ruta_carpeta = os.path.join(base_path, beach_data['name'])
        
        # Verificar si la carpeta existe
        if os.path.isdir(ruta_carpeta):
            print(f"Carpeta encontrada: {beach_data['name']} ({beach})")
            ruta_archivo = os.path.join(ruta_carpeta, 'transect_time_series_tidally_corrected.csv')
            
            # Verificar si el archivo existe
            if os.path.isfile(ruta_archivo):
                df = pd.read_csv(ruta_archivo)
                # Aseguramos que la columna de fechas esté en formato datetime (sin zona horaria)
                df['dates'] = pd.to_datetime(df['dates']).dt.tz_localize(None)  # Elimina la zona horaria
                # Cambiar los nombres de las columnas para incluir el código de la playa
                df = df.rename(columns=lambda col: f"{col}" if col != 'dates' else col)
                # Verificar columnas numéricas y aplicar interpolación (si es necesario)
                dataframes.append(df)
            else:
                print(f"Archivo no encontrado: {ruta_archivo}")
        else:
            print(f"Carpeta no encontrada: {beach_data['name']}")

    # Verificar si se han cargado DataFrames
    if dataframes:
        # Combinar los DataFrames en uno solo, uniendo por la columna de fechas
        df_unificado = pd.concat(dataframes, axis=0).groupby('dates').first().reset_index()

        # Filtrar y eliminar columnas "Unnamed"
        columnas_a_eliminar = [col for col in df_unificado.columns if "Unnamed" in col]
        df_unificado = df_unificado.drop(columns=columnas_a_eliminar, errors="ignore")

        # Copiar valores de *_0001 en *_0000
        for col in df_unificado.columns:
            if col.endswith("-0000"):
                codigo_playa = col[:7]  # Extrae "chi0345" de "chi0345-0000"
                col_0001 = f"{codigo_playa}-0001"  # Genera "chi0345-0001"

                if col_0001 in df_unificado.columns:  # Verifica que la columna _0001 exista
                    df_unificado[col] = df_unificado[col_0001]  # Copia valores

        # Ruta para guardar el archivo unificado en la carpeta "RESUMEN"
        ruta_resumen_csv = os.path.join(ruta_resumen, "archivo_unificado.csv")
        ruta_resumen_excel = os.path.join(ruta_resumen, "archivo_unificado.xlsx")

        # Exportar el DataFrame unificado a un archivo CSV
        df_unificado.to_csv(ruta_resumen_csv, index=False)
        print(f"El archivo CSV unificado ha sido creado: {ruta_resumen_csv}")

        # Exportar el DataFrame unificado a un archivo Excel
        df_unificado.to_excel(ruta_resumen_excel, index=False)
        print(f"El archivo Excel unificado ha sido creado: {ruta_resumen_excel}")
    else:
        print("No se han encontrado archivos para unificar.")

    return df_unificado


def rellenar_csv(input_csv_path, output_folder):
    """
    Carga un archivo CSV, rellena valores faltantes y guarda el resultado en formato CSV y Excel.

    Args:
        input_csv_path (str): Ruta del archivo CSV de entrada.
        output_folder (str): Carpeta donde se guardarán los archivos procesados.

    Returns:
        pd.DataFrame: DataFrame con los valores faltantes rellenados.
    """
    if not os.path.isfile(input_csv_path):
        raise FileNotFoundError(f"El archivo {input_csv_path} no existe.")

    # Cargar el archivo CSV
    df = pd.read_csv(input_csv_path)
    
    # Verificar si hay columnas numéricas
    numeric_columns = df.select_dtypes(include=['number']).columns
    if numeric_columns.empty:
        raise ValueError("No se encontraron columnas numéricas para procesar.")
    
    # Rellenar valores hacia adelante, hacia atrás y por interpolación
    df[numeric_columns] = df[numeric_columns].interpolate(method='nearest')
    df[numeric_columns] = df[numeric_columns].fillna(method='ffill').fillna(method='bfill')
    df[numeric_columns] = df[numeric_columns].interpolate(method='nearest')

    # Verificar si la carpeta de salida existe
    if not os.path.exists(output_folder):
        os.makedirs(output_folder)

    # Generar rutas de salida
    base_name = os.path.basename(input_csv_path).replace('.csv', '')
    output_csv_path = os.path.join(output_folder, f"{base_name}_rellenado.csv")
    output_excel_path = os.path.join(output_folder, f"{base_name}_rellenado.xlsx")

    # Guardar los resultados
    df.to_csv(output_csv_path, index=False)
    print(f"Archivo CSV procesado guardado en: {output_csv_path}")
    
    df.to_excel(output_excel_path, index=False)
    print(f"Archivo Excel procesado guardado en: {output_excel_path}")

    return df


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
        norm = TwoSlopeNorm(vmin=-150, vcenter=0, vmax=150)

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


def erosion_accretion_xt_equidistante(filepath, transectos, diferencias, region, ruta, lista_playas):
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

   #Creamos paleta de colores
   colors = [(0, 'red'), (0.5, 'white'), (1, 'blue')]  # Define la transición de colores
   cmap = LinearSegmentedColormap.from_list('custom_cmap', colors, N=256)

   # Crear el normalizador con el valor 0 en el medio
   norm = TwoSlopeNorm(vmin=-200, vcenter=0, vmax=200)

   # Crear un nuevo índice basado en años equidistantes
   num_years = len(unique_years)
   data_len = len(diferencias)
   year_indices = np.linspace(0, data_len, num_years, endpoint=False, dtype=int)
 
   # Crear el gráfico de color usando pcolormesh
   #c = ax_pcolormesh.pcolormesh(diferencias.T, cmap=cmap, norm=norm, shading='auto')
   c = ax_pcolormesh.pcolormesh(diferencias.T, cmap=cmap, norm=norm, shading='auto')
   
   # Añadir una barra de color para mostrar la escala de valores
   colorbar = fig.colorbar(c, ax=ax_pcolormesh, pad=0.01)
   colorbar.set_label('Distance from average position [m]', rotation=90, labelpad=5)

   # Configurar las etiquetas de los ejes
   ax_pcolormesh.set_xlabel('Time')
   ax_pcolormesh.set_ylabel('Transects')
   ax_pcolormesh.set_title(f'Erosion/Accretion {region}')

   # Filtrar los años para mostrar solo los múltiplos de 2
   years_multiple_of_2 = [year for year in unique_years if year % 2 == 0]

   # Si el último año no está en la lista de múltiplos de 2, agrégalo manualmente
   last_year = unique_years[-1]
   if last_year not in years_multiple_of_2:
      years_multiple_of_2.append(last_year)
      years_multiple_of_2.sort()  # Ordenar la lista

   # Ajustar los índices de los años múltiplos de 2
   years_indices_multiple_of_2 = np.linspace(0, data_len, num_years, endpoint=False, dtype=int)[[np.where(unique_years == year)[0][0] for year in years_multiple_of_2]]

   # Configurar las etiquetas de los ticks del eje x (cada 2 años), rotadas en 90 grados
   ax_pcolormesh.set_xticks(year_indices)         #years_indices_multiple_of_2)
   ax_pcolormesh.set_xticklabels(unique_years,rotation=90)         #years_multiple_of_2, rotation=90)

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

   plt.show()

   fig.savefig(ruta + f'/Erosion_Accretion_xt_equidistante_{region}.png')


def erosion_accretion_binario(filepath, transectos, diferencias, region, ruta, lista_playas):
    # Crear una figura con GridSpec para ajustar los tamaños
    fig = plt.figure(figsize=[25, 12])
    gs = GridSpec(2, 2, height_ratios=[0.25, 3], width_ratios=[2.5, 0.2])

    # Crear el eje para el gráfico de barras
    ax_bar = fig.add_subplot(gs[0, 0])
    # Crear el eje para el gráfico binario
    ax_binario = fig.add_subplot(gs[1, :])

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

    # Crear una matriz binaria para el gráfico (solo dos valores: -1 y 1)
    binario = np.where(diferencias > 0, 1, -1)  # 1 para acreción, -1 para erosión

    # Definir un colormap binario con solo dos colores (sin blanco)
    cmap_binario = LinearSegmentedColormap.from_list('binary_cmap', ['red', 'blue'], N=2)
    bounds = [-1.5, 0, 1.5]  # Solo dos categorías: -1 y 1
    norm_binario = BoundaryNorm(bounds, cmap_binario.N)

    # Crear el gráfico binario usando pcolormesh
    c = ax_binario.pcolormesh(binario.T, cmap=cmap_binario, norm=norm_binario, shading='auto')

    # Añadir una barra de color para mostrar la escala de valores
    colorbar = fig.colorbar(c, ax=ax_binario, pad=0.01, ticks=[-1, 1])
    colorbar.set_label('Binary Change', rotation=90, labelpad=5)
    colorbar.ax.set_yticklabels(['Erosion', 'Accretion'])

    # Configurar las etiquetas de los ejes
    ax_binario.set_xlabel('Time')
    ax_binario.set_ylabel('Transects')
    ax_binario.set_title(f'Binary Erosion/Accretion {region}')

    # Filtrar los años para mostrar solo los múltiplos de 2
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
    ax_binario.set_xticks(years_indices_multiple_of_2)
    ax_binario.set_xticklabels(years_multiple_of_2, rotation=90)

    # Configurar el eje y para mostrar solo el código de la playa en la mitad de la sección
    transecto_inicio = 0
    pos_y = []  # Lista para almacenar las posiciones del eje y para cada playa
    etiquetas_y = []  # Lista para almacenar los códigos de las playas

    # Dividir los transectos por playa
    for playa, (codigo_playa, transectos_por_playa) in lista_playas.items():
       # Obtener el punto medio de la sección de transectos de esta playa
       num_transectos = len(transectos_por_playa)
       mid_point = transecto_inicio + num_transectos // 2  # Punto medio para colocar el código de playa
       pos_y.append(mid_point)
       etiquetas_y.append(playa)
       transecto_inicio += num_transectos  # Actualizar el inicio del siguiente grupo de transectos

    ax_binario.set_yticks(pos_y)
    ax_binario.set_yticklabels(etiquetas_y)
    plt.show()

    # Guardar la figura
    fig.savefig(ruta + f'/Binary_Erosion_Accretion_{region}.png')



def generar_lista_playas(filepath, country_info, region):
    """
    Genera un diccionario de playas y transectos a partir de un archivo CSV unificado y un diccionario de playas.

    Parameters:
    - ruta_series: La ruta donde se encuentran los archivos CSV unificados de cada playa.
    - diccionario_playas: Diccionario con los nombres de las playas y sus códigos (por ejemplo, 'PLAYA_MATANZAS': 'chi0345').

    Returns:
    - lista_playas: Diccionario con los códigos de playa como claves y los transectos correspondientes como valores.
    """
    lista_playas = {}


    for beach in reversed(list(country_info["region"][region].keys())):
        beach_data = country_info["region"][region][beach]

        # Construir la ruta del archivo CSV de cada playa
        ruta_archivo = os.path.join(filepath, beach_data['name'], 'transect_time_series_tidally_corrected.csv')

        if os.path.exists(ruta_archivo):  # Verificar si el archivo existe
            # Leer el archivo CSV de la playa
            serie = pd.read_csv(ruta_archivo, sep=',')
            
            # Identificar los transectos disponibles en el archivo de la playa
            transectos = [col for col in serie.columns if col != 'dates']  # Suponiendo que 'dates' es la columna de fechas

            # Guardar el rango de transectos para esa playa
            lista_playas[beach_data['name']] = beach, range(len(transectos))  # Número de transectos en esta playa
        else:
            print(f"Advertencia: No se encontró el archivo para {beach_data['name']}")

    return lista_playas


import matplotlib.pyplot as plt
from matplotlib.gridspec import GridSpec
from matplotlib.colors import LinearSegmentedColormap, BoundaryNorm
import matplotlib.image as mpimg
import numpy as np
import pandas as pd
import os


def Erosion_Accretion_xt2(diferencias, results_folder, region, nombre, transecto_inicial, ruta):
   # Crear una figura con GridSpec para ajustar los tamaños
   
    # Crear una figura con GridSpec para ajustar los tamaños
   fig = plt.figure(figsize=[20, 10])
   gs = GridSpec(2, 3, height_ratios=[10, 3], width_ratios=[4, 15, 1.7])




   # Crear el eje para el gráfico de barras
   ax_bar = fig.add_subplot(gs[1, 1])
   # Crear el eje para el gráfico de pcolormesh
   ax_pcolormesh = fig.add_subplot(gs[0, 1:])

   # Obtener los años para las etiquetas del eje x
   years = diferencias.index.year
   count_per_year = pd.Series(years).value_counts().sort_index()
   unique_years = np.unique(years)
   unique_years_indices = [np.where(years == year)[0][0] for year in unique_years]

   # Crear el gráfico de barras
   ax_bar.bar(count_per_year.index, count_per_year.values, color='skyblue')
   ax_bar.set_ylabel('Images', fontsize=8)
   ax_bar.set_xlim([years.min(), years.max() + 1])
   ax_bar.set_xticks(unique_years)
   ax_bar.set_xticklabels(unique_years, rotation=90)

   # Ajustar el normalizador si los valores no están balanceados
   if diferencias.values.min() >= 0 or diferencias.values.max() <= 0:
      print(f"Advertencia: Valores desbalanceados (solo positivos o negativos) en {nombre}")
      norm = Normalize(vmin=-150, vmax=150)

   else:
      norm = TwoSlopeNorm(vmin=-150, vcenter=0, vmax=150)


   # Crear el colormap para los valores actuales
   colors = [(0, 'red'), (0.5, 'white'), (1, 'blue')]  # Define la transición de colores
   cmap = LinearSegmentedColormap.from_list('custom_cmap', colors, N=256)
   ###

   # Crear un nuevo índice basado en años equidistantes
   num_years = len(unique_years)
   data_len = len(diferencias)
   year_indices = np.linspace(0, data_len, num_years, endpoint=False, dtype=int)

   # Crear el gráfico de color usando pcolormesh
   c = ax_pcolormesh.pcolormesh(diferencias.T, cmap=cmap, norm=norm, shading='auto')
   
   # Añadir una barra de color para mostrar la escala de valores
   colorbar = fig.colorbar(c, ax=ax_pcolormesh, pad=0.01)
   colorbar.set_label('Distance from average position [m]', rotation=90, labelpad=5, fontsize=8)


   # Configurar las etiquetas de los ejes
   ax_pcolormesh.set_xlabel('Time', fontsize=8)
   ax_pcolormesh.set_ylabel('Transects', fontsize=8)
   ax_pcolormesh.set_title(f'Erosion/Acretion {region} Beach', fontsize=10)

   # Filtrar los años para mostrar solo los múltiplos de 2
   years_multiple_of_2 = [year for year in unique_years if year % 2 == 0]

   # Si el último año no está en la lista de múltiplos de 2, agrégalo manualmente
   last_year = unique_years[-1]
   if last_year not in years_multiple_of_2:
      years_multiple_of_2.append(last_year)
      years_multiple_of_2.sort()  # Ordenar la lista

   # Ajustar los índices de los años múltiplos de 2
   year_indices = np.linspace(0, data_len, num_years, endpoint=False, dtype=int)
   #years_indices_multiple_of_2 = np.linspace(0, data_len, num_years, endpoint=False, dtype=int)[[np.where(unique_years == year)[0][0] for year in years_multiple_of_2]]
   years_indices_multiple_of_2 = [unique_years_indices[unique_years.tolist().index(year)] for year in years_multiple_of_2]

   # Configurar las etiquetas de los ticks del eje x (cada 2 años), rotadas en 90 grados
   ax_pcolormesh.set_xticks(years_indices_multiple_of_2)
   ax_pcolormesh.set_xticklabels(years_multiple_of_2, rotation=90)

   # Configurar las etiquetas de los ticks del eje y (enumeración del 0 al 39)
   ax_pcolormesh.set_yticks(np.arange(diferencias.shape[1]) + 0.5)
   ax_pcolormesh.set_yticklabels(np.arange(diferencias.shape[1]) + transecto_inicial)

   plt.show()

   fig.savefig(ruta + f'/Erosion_Accretion_xt_{nombre}.png')
